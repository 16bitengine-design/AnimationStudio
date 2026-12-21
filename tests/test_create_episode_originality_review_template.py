import unittest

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

    def test_malformed_comparison_is_rejected(self):
        with self.assertRaises(ValueError):
            build_template({"comparisons": [{"same_channel": True}]})


if __name__ == "__main__":
    unittest.main()
