import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from scripts.select_topics import select_topics


CHANNELS = ["consequence-engine", "feelings-have-physics"]


def topic(topic_id, score=84, status="production_ready", checked=True):
    return {
        "id": topic_id,
        "status": status,
        "quality": {
            "originality": 4, "clarity": 4, "emotional_impact": 4,
            "visual_potential": 5, "pacing": 4, "payoff": 4,
        },
        "quality_score": score,
        "duplicate_check": {
            "checked": checked, "scope": "all_five_channels", "result": "clear"
        },
    }


class SelectTopicsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "studio").mkdir()
        (self.root / "topics").mkdir()
        config = {"channels": [
            {"id": cid, "library": f"topics/{cid}.json"} for cid in CHANNELS
        ]}
        (self.root / "studio/channels.json").write_text(json.dumps(config), encoding="utf-8")
        for cid in CHANNELS:
            self.write_library(cid, [topic("topic-z"), topic("topic-a")])

    def tearDown(self):
        self.temp.cleanup()

    def write_library(self, cid, topics):
        (self.root / f"topics/{cid}.json").write_text(
            json.dumps({"channel_id": cid, "topics": topics}), encoding="utf-8"
        )

    def test_selects_highest_score_then_stable_id_and_all_channels(self):
        result = select_topics(self.root, now=datetime(2026, 12, 19, tzinfo=timezone.utc))
        self.assertEqual(result["new_reservations"], 2)
        self.assertEqual([r["topic_id"] for r in result["results"]], ["topic-a", "topic-a"])
        ledger = json.loads((self.root / "episodes/selection-ledger.json").read_text())
        self.assertEqual(len(ledger["reservations"]), 2)
        self.assertTrue(all(r["state"] == "reserved" for r in ledger["reservations"]))

    def test_repeat_run_never_reuses_reserved_topic(self):
        select_topics(self.root)
        result = select_topics(self.root)
        self.assertEqual([r["topic_id"] for r in result["results"]], ["topic-z", "topic-z"])

    def test_exhausted_channel_is_reported_without_fake_selection(self):
        self.write_library(CHANNELS[0], [topic("topic-a")])
        result = select_topics(self.root, CHANNELS[0])
        self.assertEqual(result["new_reservations"], 1)
        second = select_topics(self.root, CHANNELS[0])
        self.assertEqual(second["results"][0]["status"], "no_eligible_unused_topic")
        self.assertEqual(second["new_reservations"], 0)

    def test_invalid_score_or_duplicate_review_is_not_eligible(self):
        self.write_library(CHANNELS[0], [topic("topic-a", score=99), topic("topic-b", checked=False)])
        result = select_topics(self.root, CHANNELS[0])
        self.assertEqual(result["new_reservations"], 0)

    def test_dry_run_does_not_write_ledger(self):
        result = select_topics(self.root, dry_run=True)
        self.assertEqual(result["new_reservations"], 2)
        self.assertFalse((self.root / "episodes/selection-ledger.json").exists())

    def test_channel_reservations_are_isolated(self):
        result = select_topics(self.root, CHANNELS[0])
        self.assertEqual(result["new_reservations"], 1)
        next_result = select_topics(self.root, CHANNELS[1])
        self.assertEqual(next_result["results"][0]["topic_id"], "topic-a")

    def test_duplicate_ledger_entries_are_rejected(self):
        ledger_dir = self.root / "episodes"
        ledger_dir.mkdir()
        (ledger_dir / "selection-ledger.json").write_text(json.dumps({
            "schema_version": 1,
            "reservations": [
                {"channel_id": CHANNELS[0], "topic_id": "topic-a"},
                {"channel_id": CHANNELS[0], "topic_id": "topic-a"}
            ]
        }), encoding="utf-8")
        with self.assertRaises(ValueError):
            select_topics(self.root, CHANNELS[0])

    def test_unknown_channel_fails(self):
        with self.assertRaises(ValueError):
            select_topics(self.root, "not-a-channel")


if __name__ == "__main__":
    unittest.main()
