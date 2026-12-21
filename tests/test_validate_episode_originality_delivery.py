import json
import tempfile
import unittest
from pathlib import Path

from scripts.compare_episode_history import compare, load_history
from scripts.validate_episode_originality_delivery import REQUIRED_SCORES, validate


class EpisodeOriginalityDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.history_root = self.root / "episodes"
        self.history_root.mkdir()
        (self.history_root / "prior").mkdir()
        self.story_path = self.root / "candidate.json"
        self.report_path = self.root / "report.json"
        self.review_path = self.root / "review.json"
        self.story = {
            "episode_id": "candidate-01",
            "channel_id": "consequence-engine",
            "logline": "A paper boat redirects a river through a dry village.",
            "beats": [{"visual_action": "A boat catches a current."}],
            "shots": [{"visual_action": "Water bends around a paper boat.", "camera": "wide", "transition": "cut"}],
            "causal_chains": [{"cause": "Boat blocks a channel", "effect": "Water reaches the village"}],
            "visual_bible": {"environment": "dry village and river"},
        }
        prior = {**self.story, "episode_id": "prior-01", "channel_id": "living-blueprint",
                 "logline": "A kite redirects wind through a quiet town."}
        (self.history_root / "prior" / "story.json").write_text(json.dumps(prior), encoding="utf-8")
        self.story_path.write_text(json.dumps(self.story), encoding="utf-8")
        self.refresh_report()
        self.review = {
            "closest_prior_episode_comparisons": ["prior-01"],
            "closest_same_channel_video_comparisons": [],
            "closest_cross_channel_video_comparisons": ["prior-01"],
            "pairwise_similarity_findings": [{"episode_id": "prior-01", "human_assessment": "The stories differ in premise and visual logic.", "substantive_difference": "A boat redirects water rather than a kite redirecting wind.", "viewer_experience_difference": "The episode focuses on a community receiving water.", "decision": "distinct"}],
            "premise_and_structure_difference": "The boat redirects water; the prior episode redirects wind.",
            "distinctive_viewer_experience": "A quiet visual chain reaction with an unexpected environmental consequence.",
            "authenticity_and_internal_logic_notes": "The cause and resulting water movement are visually established.",
            "creative_review_scores": {key: 4 for key in REQUIRED_SCORES},
            "reviewer": "Human creative reviewer",
            "reviewed_at_utc": "2026-12-21T00:00:00Z",
            "decision": "approved",
            "repair_notes": "No repair required.",
            "full_history_comparison_completed": True,
        }
        self.write_review()

    def tearDown(self):
        self.temp.cleanup()

    def refresh_report(self):
        candidate = {**self.story, "_source_path": str(self.story_path.resolve())}
        report = compare(candidate, load_history(self.history_root))
        self.report_path.write_text(json.dumps(report), encoding="utf-8")

    def write_review(self):
        self.review_path.write_text(json.dumps(self.review), encoding="utf-8")

    def test_complete_approved_evidence_passes(self):
        self.assertEqual(validate(self.story_path, self.report_path, self.review_path, self.history_root), [])

    def test_tampered_report_fails(self):
        report = json.loads(self.report_path.read_text(encoding="utf-8"))
        report["comparisons"] = []
        self.report_path.write_text(json.dumps(report), encoding="utf-8")
        errors = validate(self.story_path, self.report_path, self.review_path, self.history_root)
        self.assertTrue(any("exactly match" in error for error in errors))

    def test_unapproved_or_low_score_review_fails(self):
        self.review["decision"] = "needs_repair"
        self.review["creative_review_scores"]["visual_distinctiveness"] = 3
        self.write_review()
        errors = validate(self.story_path, self.report_path, self.review_path, self.history_root)
        self.assertTrue(any("must be approved" in error for error in errors))
        self.assertTrue(any("visual_distinctiveness" in error for error in errors))


    def test_review_cannot_omit_or_reorder_reported_comparisons(self):
        self.review["closest_cross_channel_video_comparisons"] = []
        self.write_review()
        errors = validate(self.story_path, self.report_path, self.review_path, self.history_root)
        self.assertTrue(any("must match every corresponding comparison" in error for error in errors))

    def test_pairwise_review_requires_substantive_difference_and_distinct_decision(self):
        self.review["pairwise_similarity_findings"][0]["decision"] = "pending"
        self.review["pairwise_similarity_findings"][0]["substantive_difference"] = ""
        self.write_review()
        errors = validate(self.story_path, self.report_path, self.review_path, self.history_root)
        self.assertTrue(any("must be marked distinct" in error for error in errors))
        self.assertTrue(any("substantive_difference" in error for error in errors))

    def test_missing_review_fails_closed(self):
        self.review_path.unlink()
        errors = validate(self.story_path, self.report_path, self.review_path, self.history_root)
        self.assertTrue(any("missing or invalid" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
