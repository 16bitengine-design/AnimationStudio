import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.create_episode_originality_review_template import SCORE_DIMENSIONS, build_template


class OriginalityReviewTemplateTests(unittest.TestCase):
    def test_template_covers_every_same_and_cross_channel_comparison(self):
        report = {
            "history_count_compared": 2,
            "comparisons": [
                {"episode_id": "same-01", "same_channel": True},
                {"episode_id": "other-01", "same_channel": False},
            ],
        }
        template = build_template(report)
        self.assertEqual(template["closest_prior_episode_comparisons"], ["same-01", "other-01"])
        self.assertEqual(template["closest_same_channel_video_comparisons"], ["same-01"])
        self.assertEqual(template["closest_cross_channel_video_comparisons"], ["other-01"])
        self.assertEqual([x["episode_id"] for x in template["pairwise_similarity_findings"]], ["same-01", "other-01"])
        self.assertEqual(set(template["creative_review_scores"]), set(SCORE_DIMENSIONS))
        self.assertEqual(template["decision"], "pending")
        self.assertFalse(template["full_history_comparison_completed"])


    def test_cli_writes_valid_json_with_real_trailing_newline(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = root / "report.json"
            output = root / "review.json"
            report.write_text(json.dumps({
                "history_count_compared": 1,
                "candidate_episode_id": "candidate-01",
                "candidate_channel_id": "consequence-engine",
                "comparisons": [{"episode_id": "prior-01", "same_channel": True}],
            }), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "scripts/create_episode_originality_review_template.py",
                 str(report), "--output", str(output)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            raw = output.read_bytes()
            self.assertTrue(raw.endswith(b"\\n"))
            self.assertFalse(raw.endswith(b"\\\\n"))
            self.assertIsInstance(json.loads(raw), dict)

    def test_malformed_comparison_is_rejected(self):
        with self.assertRaises(ValueError):
            build_template({"comparisons": [{"same_channel": True}]})


if __name__ == "__main__":
    unittest.main()
