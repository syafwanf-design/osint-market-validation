"""Per-point recommendation and commercial score, as described in docs/rules.md.

Pure functions, standard library only. Inputs are already-collected evidence;
this module does not fetch or scrape anything.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

# Location gate: (category, max distance in metres that triggers "not recommended")
NEAR_GATE_M = 35
WIDE_GATE_M = 80
NEAR_GATE = {"cemetery", "school", "campus", "government", "police", "hospital", "sports_field"}
WIDE_GATE = {"rice_field", "farmland", "plantation", "forest", "swamp", "scrub",
             "vacant_land", "industrial", "mine", "water"}

SCORE_THRESHOLD = 55


@dataclass
class Point:
    point_id: str
    buildings_100m: int                    # building footprints within 100 m
    businesses_300m: int                   # businesses/facilities within 300 m
    photo: str                             # "panorama", "place", or "none"
    active_isps: int                       # ISPs labelled present/possible in the area
    nearby_landuse: dict = field(default_factory=dict)   # category -> distance in m
    visual_class: Optional[str] = None     # "dense" | "medium" | "sparse" after satellite check
    field_survey: Optional[dict] = None    # occupancy_pct, can_afford, door_to_door


def _houses_points(p: Point) -> int:
    if p.buildings_100m < 15 and p.visual_class:
        return {"dense": 40, "medium": 28, "sparse": 4}[p.visual_class]
    if p.buildings_100m >= 30:
        return 40
    if p.buildings_100m >= 15:
        return 28
    if p.buildings_100m >= 8:
        return 15
    return 4


def _business_points(n: int) -> int:
    if n >= 20:
        return 25
    if n >= 10:
        return 18
    if n >= 5:
        return 10
    return 3


_PHOTO_POINTS = {"panorama": 15, "place": 10, "none": 3}


def commercial_score(p: Point) -> int:
    """0-100 commercial score (rule D)."""
    competition = max(0, 20 - 3 * p.active_isps)
    return _houses_points(p) + _business_points(p.businesses_300m) + _PHOTO_POINTS[p.photo] + competition


def location_gate(p: Point) -> Optional[str]:
    """Return a reason if the point fails the land-use gate (rule B), else None."""
    hits = []
    for cat, dist in p.nearby_landuse.items():
        if (cat in NEAR_GATE and dist <= NEAR_GATE_M) or (cat in WIDE_GATE and dist <= WIDE_GATE_M):
            hits.append((dist, cat))
    if not hits:
        return None
    dist, cat = min(hits)
    return f"{cat.replace('_', ' ')} (~{round(dist)} m)"


def recommend(p: Point) -> tuple[bool, str, Optional[int]]:
    """Return (recommended, reason, commercial_score)."""
    if p.field_survey is not None:          # rule A: field data decides
        fs = p.field_survey
        if fs.get("occupancy_pct") is None or fs["occupancy_pct"] < 40:
            return False, "field survey: occupancy below 40% or not assessable", None
        if not fs.get("can_afford", False):
            return False, "field survey: households cannot afford", None
        if not fs.get("door_to_door", False):
            return False, "field survey: no door-to-door access", None
        return True, "field survey", None

    gate = location_gate(p)
    score = commercial_score(p)
    if gate:
        return False, gate, score
    if p.buildings_100m == 0 and p.visual_class in (None, "sparse"):   # rule C (simplified)
        return False, "very few houses within 100 m", score
    if p.visual_class == "sparse":
        return False, "sparse housing (satellite/photo check)", score
    if score < SCORE_THRESHOLD:
        return False, f"commercial score {score} < {SCORE_THRESHOLD}", score
    return True, f"commercial score {score}", score


def area_geo_residential(points: list[Point]) -> float:
    """Geo & residential component of the area score (0-25)."""
    results = [recommend(p) for p in points]
    share = sum(r[0] for r in results) / len(results)
    scores = [r[2] for r in results if r[2] is not None]
    mean = (sum(scores) / len(scores)) if scores else 0
    return round(12.5 * share + 12.5 * mean / 100, 1)
