import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "score_topic.py"
SPEC = importlib.util.spec_from_file_location("score_topic", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class TopicScoringTests(unittest.TestCase):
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
