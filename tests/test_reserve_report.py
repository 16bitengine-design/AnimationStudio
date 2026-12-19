import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "reserve_report.py"
SPEC = importlib.util.spec_from_file_location("reserve_report", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class ReserveReportTests(unittest.TestCase):
    def test_ready_topic_requires_score_and_full_clear_duplicate_check(self):
        topic = {
            "quality_score": 100,
            "quality": {key: 5 for key in MODULE.QUALITY_WEIGHTS},
            "duplicate_check": {
                "checked": True,
                "scope": "all_five_channels",
                "result": "clear",
            },
        }
        self.assertEqual(MODULE.is_production_ready(topic), (True, []))

    def test_high_score_without_duplicate_check_is_not_ready(self):
        valid, reasons = MODULE.is_production_ready({"quality_score": 100, "quality": {key: 5 for key in MODULE.QUALITY_WEIGHTS}})
        self.assertFalse(valid)
        self.assertTrue(any("duplicate_check" in reason for reason in reasons))

    def test_stale_saved_score_is_rejected(self):
        topic = {
            "quality_score": 100,
            "quality": {key: 4 for key in MODULE.QUALITY_WEIGHTS},
            "duplicate_check": {
                "checked": True,
                "scope": "all_five_channels",
                "result": "clear",
            },
        }
        valid, reasons = MODULE.is_production_ready(topic)
        self.assertFalse(valid)
        self.assertTrue(any("does not match" in reason for reason in reasons))

    def test_invalid_quality_rating_is_rejected(self):
        topic = {
            "quality_score": 100,
            "quality": {key: 5 for key in MODULE.QUALITY_WEIGHTS},
            "duplicate_check": {
                "checked": True,
                "scope": "all_five_channels",
                "result": "clear",
            },
        }
        topic["quality"]["payoff"] = 6
        valid, reasons = MODULE.is_production_ready(topic)
        self.assertFalse(valid)
        self.assertTrue(any("payoff" in reason for reason in reasons))

    def test_report_counts_only_valid_production_ready_topics(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            topics = root / "topics"
            topics.mkdir()
            for channel in MODULE.CHANNELS:
                library = {
                    "channel_id": channel,
                    "reserve_target": 2,
                    "topics": [],
                }
                if channel == MODULE.CHANNELS[0]:
                    library["topics"] = [
                        {
                            "id": "valid-topic",
                            "status": "production_ready",
                            "quality_score": 100,
                            "quality": {key: 5 for key in MODULE.QUALITY_WEIGHTS},
                            "duplicate_check": {
                                "checked": True,
                                "scope": "all_five_channels",
                                "result": "clear",
                            },
                        },
                        {
                            "id": "invalid-topic",
                            "status": "production_ready",
                            "quality_score": 99,
                            "quality": {key: 5 for key in MODULE.QUALITY_WEIGHTS},
                            "duplicate_check": {
                                "checked": False,
                                "scope": "all_five_channels",
                                "result": "not_checked",
                            },
                        },
                    ]
                (topics / f"{channel}.json").write_text(json.dumps(library), encoding="utf-8")
            report = MODULE.build_report(root)
            first = report["channels"][0]
            self.assertEqual(first["production_ready_count"], 1)
            self.assertEqual(first["shortfall"], 1)
            self.assertTrue(first["needs_replenishment"])
            self.assertEqual(len(first["invalid_ready_entries"]), 1)
            self.assertEqual(report["channel_count"], 5)


if __name__ == "__main__":
    unittest.main()
