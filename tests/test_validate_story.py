import copy
import unittest

from scripts.validate_story import validate_story


def valid_story():
    beats = [
        ("setup", "A small object is placed beside a narrow channel.", "The viewer sees the initial problem."),
        ("escalation", "Water begins pushing the object toward a drain.", "The situation is becoming urgent."),
        ("complication", "The object blocks a second path and redirects water.", "The first solution creates another problem."),
        ("turning_point", "A passer-by moves one stone to open a new route.", "A small action changes the outcome."),
        ("payoff", "The redirected water reaches the dry plant and it blooms.", "The original problem is resolved visually."),
    ]
    shots = []
    for i in range(10):
        shots.append({
            "shot_id": f"shot-{i + 1:02d}",
            "start_seconds": i * 3,
            "end_seconds": (i + 1) * 3,
            "visual_action": f"Visible action number {i + 1} advances the story.",
            "camera": "Close-up tracking view",
            "transition": "Cut on movement",
            "continuity_notes": "Keep the blue paper boat visible.",
        })
    return {
        "episode_id": "consequence-engine-paper-boat",
        "channel_id": "consequence-engine",
        "topic_id": "the-paper-boat-detour",
        "logline": "A tiny paper boat redirects rainwater and unexpectedly saves a seedling.",
        "beats": [
            {"name": name, "visual_action": action, "audience_understands": meaning}
            for name, action, meaning in beats
        ],
        "shots": shots,
        "continuity": [
            {"element": "paper boat", "rule": "Keep the boat folded and blue in every shot."},
            {"element": "seedling", "rule": "The seedling remains beside the cracked pavement."},
        ],
        "mute_test": {
            "essential_plot_is_visual": True,
            "test_notes": "The water path and plant recovery communicate the entire plot without sound.",
        },
    }


class StoryValidationTests(unittest.TestCase):
    def test_valid_wordless_story_passes(self):
        self.assertEqual(validate_story(valid_story()), [])

    def test_wrong_beat_order_fails(self):
        story = valid_story()
        story["beats"][3]["name"] = "payoff"
        self.assertTrue(any("ordered story beats" in e for e in validate_story(story)))

    def test_shot_gap_and_duration_fail(self):
        story = valid_story()
        story["shots"][4]["start_seconds"] = 15.5
        story["shots"][-1]["end_seconds"] = 50
        errors = validate_story(story)
        self.assertTrue(any("no gaps or overlaps" in e for e in errors))
        self.assertTrue(any("30–45 seconds" in e for e in errors))

    def test_mute_test_is_mandatory(self):
        story = valid_story()
        story["mute_test"]["essential_plot_is_visual"] = False
        self.assertTrue(any("mute_test" in e for e in validate_story(story)))

    def test_missing_continuity_fails(self):
        story = valid_story()
        story["continuity"] = []
        self.assertTrue(any("at least two persistent" in e for e in validate_story(story)))

    def test_too_few_shots_fails(self):
        story = valid_story()
        story["shots"] = story["shots"][:5]
        self.assertTrue(any("between 8 and 18" in e for e in validate_story(story)))


if __name__ == "__main__":
    unittest.main()
