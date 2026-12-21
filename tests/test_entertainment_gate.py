import unittest

from scripts.validate_entertainment_gate import DIMENSIONS, validate_review


def story():
    return {"episode_id": "clockwork-pigeon-01"}


def review():
    return {
        "episode_id": "clockwork-pigeon-01",
        "decision": "approved",
        "reviewer": "Human reviewer",
        "reviewed_at_utc": "2026-12-21T08:00:00Z",
        "scores": {dimension: 4 for dimension in DIMENSIONS},
        "hook_evidence": "A pigeon steals a glowing key from a clock tower.",
        "protagonist_and_goal": "The pigeon wants to return the key to its hidden nest.",
        "conflict_and_stakes": "The tower begins losing time as the key is carried away.",
        "escalation_evidence": "Each attempted shortcut makes the tower behave more strangely.",
        "payoff_evidence": "The nest is revealed to be the missing clock mechanism.",
        "thumbnail_concept": "A pigeon holding a glowing key above a clock face.",
        "hard_rejection_check": "Reviewed all hard rejection conditions and found none.",
        "hard_rejections_found": False,
    }


class EntertainmentGateTests(unittest.TestCase):
    def test_complete_strong_review_passes(self):
        self.assertEqual(validate_review(story(), review()), [])

    def test_low_entertainment_score_blocks(self):
        candidate = review()
        candidate["scores"]["opening_hook"] = 3
        self.assertTrue(any("below 4/5" in error for error in validate_review(story(), candidate)))

    def test_missing_payoff_evidence_blocks(self):
        candidate = review()
        candidate["payoff_evidence"] = ""
        self.assertTrue(any("payoff_evidence" in error for error in validate_review(story(), candidate)))

    def test_unapproved_review_blocks(self):
        candidate = review()
        candidate["decision"] = "revise"
        self.assertTrue(any("must be approved" in error for error in validate_review(story(), candidate)))

    def test_wrong_episode_review_blocks(self):
        candidate = review()
        candidate["episode_id"] = "another-episode"
        self.assertTrue(any("must match" in error for error in validate_review(story(), candidate)))

    def test_hard_rejection_blocks(self):
        candidate = review()
        candidate["hard_rejections_found"] = True
        self.assertTrue(any("hard rejection" in error.lower() for error in validate_review(story(), candidate)))


if __name__ == "__main__":
    unittest.main()
