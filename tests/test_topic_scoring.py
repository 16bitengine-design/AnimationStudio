import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "score_topic.py"
SPEC = importlib.util.spec_from_file_location("score_topic", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class TopicScoringTests(unittest.TestCase):
    def test_high_score_requires_full_five_channel_duplicate_check(self):
        check = {"checked": True, "scope": "one_channel", "result": "clear"}
        self.assertFalse(MODULE.is_production_ready(100, check))

    def test_full_clear_check_and_threshold_pass(self):
        check = {"checked": True, "scope": "all_five_channels", "result": "clear"}
        self.assertTrue(MODULE.is_production_ready(75, check))

    def test_incomplete_duplicate_check_fails(self):
        self.assertFalse(MODULE.is_production_ready(100, None))
        self.assertFalse(MODULE.is_production_ready(100, {"checked": False, "scope": "all_five_channels", "result": "clear"}))
        self.assertFalse(MODULE.is_production_ready(100, {"checked": True, "scope": "all_five_channels", "result": "possible_match"}))
        self.assertFalse(MODULE.is_production_ready(74, {"checked": True, "scope": "all_five_channels", "result": "clear"}))

    def test_maximum_score_is_100(self):
        ratings = {key: 5 for key in MODULE.WEIGHTS}
        self.assertEqual(MODULE.score_topic(ratings), 100)

    def test_minimum_score_is_20(self):
        ratings = {key: 1 for key in MODULE.WEIGHTS}
        self.assertEqual(MODULE.score_topic(ratings), 20)

    def test_invalid_rating_is_rejected(self):
        ratings = {key: 5 for key in MODULE.WEIGHTS}
        ratings["originality"] = 6
        with self.assertRaises(ValueError):
            MODULE.score_topic(ratings)

    def test_missing_dimension_is_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.score_topic({"originality": 5})


if __name__ == "__main__":
    unittest.main()
