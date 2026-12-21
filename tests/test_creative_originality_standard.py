import copy
import json
import unittest
from pathlib import Path

from scripts.validate_creative_originality_standard import validate


class CreativeOriginalityStandardTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "production" / "creative-originality-standard.json"
        self.policy = json.loads(path.read_text(encoding="utf-8"))

    def test_committed_policy_is_valid(self):
        self.assertEqual(validate(self.policy), [])

    def test_rejects_missing_reuse_prohibition(self):
        policy = copy.deepcopy(self.policy)
        del policy["prohibited"]["reused_content"]
        self.assertTrue(any("prohibited-content" in error for error in validate(policy)))

    def test_rejects_weak_creative_score_threshold(self):
        policy = copy.deepcopy(self.policy)
        policy["creative_review"]["minimum_score_each"] = 3
        self.assertTrue(any("at least 4/5" in error for error in validate(policy)))

    def test_rejects_missing_viewer_experience_rule(self):
        policy = copy.deepcopy(self.policy)
        policy["viewer_experience"].pop()
        self.assertTrue(any("viewer-experience" in error for error in validate(policy)))

    def test_rejects_missing_video_to_video_comparison(self):
        policy = copy.deepcopy(self.policy)
        del policy["video_to_video_comparison"]["mandatory_pairwise_rule"]
        self.assertTrue(any("video-to-video" in error for error in validate(policy)))

    def test_rejects_missing_same_channel_history_record(self):
        policy = copy.deepcopy(self.policy)
        policy["episode_review_record"]["required_fields"].remove("closest_same_channel_video_comparisons")
        self.assertTrue(any("episode review fields" in error for error in validate(policy)))

    def test_rejects_fixed_story_beat_sequence(self):
        policy = copy.deepcopy(self.policy)
        policy["production_policy"]["no_fixed_story_beat_sequence"] = False
        self.assertTrue(any("universal story beat sequence" in error for error in validate(policy)))

    def test_rejects_disabled_quality_over_quantity(self):
        policy = copy.deepcopy(self.policy)
        policy["production_policy"]["quality_over_quantity"] = False
        self.assertTrue(any("quality-over-quantity" in error for error in validate(policy)))


if __name__ == "__main__":
    unittest.main()
