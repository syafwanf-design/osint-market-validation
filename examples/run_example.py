"""Score the synthetic example area and print one line per point."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from osint_mv import Point, recommend, area_geo_residential  # noqa: E402

data = json.loads((ROOT / "examples" / "synthetic_area.json").read_text())
points = [Point(**p) for p in data["points"]]

print(f"{data['area']} (synthetic)\n")
print(f"{'Point':<6} {'Label':<17} {'Score':>5}  Reason")
for p in points:
    ok, reason, score = recommend(p)
    label = "Recommended" if ok else "Not recommended"
    print(f"{p.point_id:<6} {label:<17} {score if score is not None else '-':>5}  {reason}")

print(f"\nGeo & residential component: {area_geo_residential(points)} / 25")
