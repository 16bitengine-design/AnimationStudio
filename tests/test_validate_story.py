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
            "start_seconds": i * 5,
            "end_seconds": (i + 1) * 5,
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
        "visual_bible": {\n            "art_direction": "Painterly dimensional 2D with tactile cinematic detail.",\n            "environment": "A rainy street corner with textured pavement and a visible drain.",\n            "palette": "Deep teal, slate grey, amber paper and muted moss green.",\n            "lighting": "Soft overcast skylight with reflective highlights and shadows.",\n            "materials": "Fibrous folded paper, rough stone, wet asphalt and damp soil.",\n            "hero_subjects": "A folded amber boat and a small drooping seedling.",\n            "continuity_anchors": "The boat stays amber and the seedling stays in its pavement crack.",\n        },\n        "shots": shots,
        "causal_chains": [
            {
                "id": "runoff-to-plant",
                "cause": "Rain falls on the sloping pavement over time.",
                "visible_evidence": ["shot-01", "shot-02"],
                "effect": "Runoff reaches the crack beside the plant.",
                "effect_evidence": ["shot-03", "shot-04"],
                "delayed_result": "The plant recovers after its roots receive water.",
                "result_evidence": ["shot-05", "shot-06"],
            },
            {
                "id": "boat-journey",
                "cause": "The existing gutter current carries the boat.",
                "visible_evidence": ["shot-01", "shot-02"],
                "effect": "The boat settles beside the drain.",
                "effect_evidence": ["shot-03", "shot-04"],
                "independence_rule": "The boat does not cause runoff to reach the plant.",
            },
        ],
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

    def test_missing_visual_bible_fails(self):\n        story = valid_story()\n        story.pop("visual_bible")\n        self.assertTrue(any("visual_bible" in e for e in validate_story(story)))\n\n    def test_incomplete_visual_bible_fails(self):\n        story = valid_story()\n        story["visual_bible"]["lighting"] = "dim"\n        self.assertTrue(any("visual_bible.lighting" in e for e in validate_story(story)))\n\n    def test_wrong_beat_order_fails(self):
        story = valid_story()
        story["beats"][3]["name"] = "payoff"
        self.assertTrue(any("beats must follow" in e for e in validate_story(story)))

    def test_shot_gap_and_duration_fail(self):
        story = valid_story()
        story["shots"][4]["start_seconds"] = 20.5
        story["shots"][-1]["end_seconds"] = 44
        errors = validate_story(story)
        self.assertTrue(any("no gaps or overlaps" in e for e in errors))
        self.assertTrue(any("45–60 seconds" in e for e in errors))

    def test_50_second_story_passes(self):
        story = valid_story()
        story["shots"][-1]["end_seconds"] = 50
        self.assertEqual(validate_story(story), [])

    def test_44_second_story_fails(self):
        story = valid_story()
        story["shots"][-1]["end_seconds"] = 44
        self.assertTrue(any("45–60 seconds" in e for e in validate_story(story)))

    def test_61_second_story_fails(self):
        story = valid_story()
        story["shots"][-1]["end_seconds"] = 61
        self.assertTrue(any("45–60 seconds" in e for e in validate_story(story)))

    def test_mute_test_is_mandatory(self):
        story = valid_story()
        story["mute_test"]["essential_plot_is_visual"] = False
        self.assertTrue(any("mute_test" in e for e in validate_story(story)))

    def test_missing_continuity_fails(self):
        story = valid_story()
        story["continuity"] = []
        self.assertTrue(any("at least two persistent" in e for e in validate_story(story)))


    def test_missing_causal_chain_fails(self):
        story = valid_story()
        story.pop("causal_chains")
        self.assertTrue(any("Missing fields" in e and "causal_chains" in e for e in validate_story(story)))

    def test_invalid_causal_shot_reference_fails(self):
        story = valid_story()
        story["causal_chains"][0]["effect_evidence"] = ["shot-99"]
        self.assertTrue(any("effect_evidence" in e for e in validate_story(story)))

    def test_independence_rule_is_required_to_be_clear_when_present(self):
        story = valid_story()
        story["causal_chains"][1]["independence_rule"] = "No."
        self.assertTrue(any("independence_rule" in e for e in validate_story(story)))

    def test_too_few_shots_fails(self):
        story = valid_story()
        story["shots"] = story["shots"][:5]
        self.assertTrue(any("between 8 and 18" in e for e in validate_story(story)))


if __name__ == "__main__":
    unittest.main()
