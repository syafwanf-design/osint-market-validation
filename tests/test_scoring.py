import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from osint_mv import Point, commercial_score, location_gate, recommend  # noqa: E402


class ScoringTests(unittest.TestCase):
    def test_max_score(self):
        p = Point("a", buildings_100m=40, businesses_300m=25, photo="panorama", active_isps=0)
        self.assertEqual(commercial_score(p), 100)

    def test_visual_class_overrides_low_building_count(self):
        p = Point("b", buildings_100m=5, businesses_300m=0, photo="none", active_isps=0, visual_class="dense")
        self.assertEqual(commercial_score(p), 40 + 3 + 3 + 20)

    def test_competition_floor_is_zero(self):
        p = Point("c", buildings_100m=0, businesses_300m=0, photo="none", active_isps=10)
        self.assertEqual(commercial_score(p), 4 + 3 + 3 + 0)

    def test_gate_near_and_wide(self):
        self.assertIsNotNone(location_gate(Point("d", 30, 20, "panorama", 1, {"school": 30})))
        self.assertIsNone(location_gate(Point("e", 30, 20, "panorama", 1, {"school": 50})))
        self.assertIsNotNone(location_gate(Point("f", 30, 20, "panorama", 1, {"forest": 75})))

    def test_threshold(self):
        ok, _, score = recommend(Point("g", 18, 7, "place", 3))
        self.assertEqual(score, 28 + 10 + 10 + 11)
        self.assertTrue(ok)
        ok, _, score = recommend(Point("h", 9, 4, "none", 4))
        self.assertLess(score, 55)
        self.assertFalse(ok)

    def test_sparse_always_rejected(self):
        ok, reason, _ = recommend(Point("i", 6, 30, "panorama", 0, visual_class="sparse"))
        self.assertFalse(ok)
        self.assertIn("sparse", reason)

    def test_field_survey_wins(self):
        p = Point("j", 0, 0, "none", 9, field_survey={"occupancy_pct": 80, "can_afford": True, "door_to_door": True})
        self.assertTrue(recommend(p)[0])
        p.field_survey["occupancy_pct"] = 30
        self.assertFalse(recommend(p)[0])


if __name__ == "__main__":
    unittest.main()
