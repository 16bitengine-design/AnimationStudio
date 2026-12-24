import unittest

from scripts.validate_story import validate_story


def valid_story():
    beats = [
        ("setup", "A small object is placed beside a narrow channel.", "The viewer sees the initial problem."),
        ("escalation", "A small paper boat drifts in the existing gutter current.", "The situation is becoming urgent."),
        ("complication", "Rainwater slowly spreads over sloping pavement toward a thirsty seedling.", "The rainwater continues independently of the boat."),
        ("turning_point", "Separate runoff patches gather beside the seedling and darken its soil.", "The soil gradually becomes damp around the plant."),
        ("payoff", "After time passes, the watered seedling slowly lifts and blooms.", "The original problem is resolved visually."),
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
            "continuity_notes": "Keep the amber folded paper boat consistent.",
        })
    return {
        "episode_id": "consequence-engine-paper-boat",
        "channel_id": "consequence-engine",
        "topic_id": "the-paper-boat-detour",
        "duration_seconds": 50,
        "logline": "A paper boat drifts along a gutter while rainwater independently reaches a wilted seedling.",
        "beats": [
            {"name": name, "visual_action": action, "audience_understands": meaning}
            for name, action, meaning in beats
        ],
        "visual_bible": {
            "art_direction": "Painterly dimensional 2D with tactile cinematic detail.",
            "environment": "A rainy street corner with textured pavement and a visible drain.",
            "palette": "Deep teal, slate grey, amber paper and muted moss green.",
            "lighting": "Soft overcast skylight with reflective highlights and shadows.",
            "materials": "Fibrous folded paper, rough stone, wet asphalt and damp soil.",
            "hero_subjects": "A folded amber boat and a small drooping seedling.",
            "continuity_anchors": "The boat stays amber and the seedling stays in its pavement crack.",
        },
        "shots": shots,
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
            {"element": "paper boat", "rule": "Keep the boat folded from amber paper in every shot."},
            {"element": "seedling", "rule": "The seedling remains beside the cracked pavement."},
        ],
        "ambient_continuity": [{
            "element": "rainfall",
            "required": True,
            "coverage_shots": [shot["shot_id"] for shot in shots],
            "visual_behavior": "Rain remains visible continuously across the entire episode.",
            "audio_behavior": "A continuous rain ambience spans every shot without silent gaps.",
        }],
        "mute_test": {
            "essential_plot_is_visual": True,
            "test_notes": "The water path and plant recovery communicate the entire plot without sound.",
        },
    }


class StoryValidationTests(unittest.TestCase):
    def test_valid_wordless_story_passes(self):
        self.assertEqual(validate_story(valid_story()), [])

    def test_missing_visual_bible_fails(self):
        story = valid_story()
        story.pop("visual_bible")
        self.assertTrue(any("visual_bible" in e for e in validate_story(story)))

    def test_incomplete_visual_bible_fails(self):
        story = valid_story()
        story["visual_bible"]["lighting"] = "dim"
        self.assertTrue(any("visual_bible.lighting" in e for e in validate_story(story)))

    def test_episode_specific_nonstandard_beat_names_pass(self):
        story = valid_story()
        names = ["a strange arrival", "unexpected bargain", "quiet reversal", "new consequence", "open-ended image"]
        for beat, name in zip(story["beats"], names):
            beat["name"] = name
        self.assertEqual(validate_story(story), [])

    def test_different_beat_count_passes(self):
        story = valid_story()
        story["beats"] = story["beats"][:3]
        self.assertEqual(validate_story(story), [])


    def test_shot_gap_and_duration_fail(self):
        story = valid_story()
        story["shots"][4]["start_seconds"] = 20.5
        story["shots"][-1]["end_seconds"] = 29
        errors = validate_story(story)
        self.assertTrue(any("no gaps or overlaps" in e for e in errors))
        self.assertTrue(any("45–60 seconds" in e for e in errors))

    def test_50_second_story_passes(self):
        story = valid_story()
        story["shots"][-1]["end_seconds"] = 50
        self.assertEqual(validate_story(story), [])

    def test_declared_duration_mismatch_fails(self):
        story = valid_story()
        story["duration_seconds"] = 49
        self.assertTrue(any("duration_seconds must match" in e for e in validate_story(story)))

    def test_44_second_story_fails(self):
        story = valid_story()
        story["shots"][-1]["end_seconds"] = 44
        self.assertTrue(any("45–60 seconds" in e for e in validate_story(story)))

    def test_45_second_story_passes(self):
        story = valid_story()
        for index, shot in enumerate(story["shots"]):
            shot["start_seconds"] = index * 4.5
            shot["end_seconds"] = (index + 1) * 4.5
        story["duration_seconds"] = 45
        self.assertEqual(validate_story(story), [])

    def test_61_second_story_fails(self):
        story = valid_story()
        story["shots"][-1]["end_seconds"] = 61
        self.assertTrue(any("45–60 seconds" in e for e in validate_story(story)))

    def test_mute_test_is_mandatory(self):
        story = valid_story()
        story["mute_test"]["essential_plot_is_visual"] = False
        self.assertTrue(any("mute_test" in e for e in validate_story(story)))

    def test_ambient_continuity_must_cover_every_shot(self):
        story = valid_story()
        story["ambient_continuity"][0]["coverage_shots"].remove("shot-05")
        self.assertTrue(any("cover every shot" in e for e in validate_story(story)))

    def test_missing_ambient_continuity_fails(self):
        story = valid_story()
        story.pop("ambient_continuity")
        self.assertTrue(any("ambient_continuity" in e for e in validate_story(story)))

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


    def test_one_note_is_allowed_when_story_needs_it(self):
        story = valid_story()
        story["notes"] = [{
            "message": "YOU DO NOT QUALIFY", "sender": "Admissions office", "recipient": "Applicant",
            "narrative_purpose": "The rejection triggers the character's next decision.",
            "recipient_response": "The recipient shows disbelief and disappointment without words.",
            "written_reply_allowed": False, "spoken_words_allowed": False,
            "nonverbal_vocalisations": ["quiet gasp", "disappointed sigh"],
        }]
        self.assertEqual(validate_story(story), [])

    def test_zero_notes_is_valid(self):
        story = valid_story()
        self.assertEqual(validate_story(story), [])
        story["notes"] = []
        self.assertEqual(validate_story(story), [])

    def test_two_notes_fail(self):
        story = valid_story()
        note = {"message": "One message", "sender": "A", "recipient": "B",
                "narrative_purpose": "This message changes the situation.",
                "recipient_response": "The recipient reacts through visible action.",
                "written_reply_allowed": False, "spoken_words_allowed": False}
        story["notes"] = [note, dict(note)]
        self.assertTrue(any("zero or one note only" in e for e in validate_story(story)))

    def test_written_reply_to_note_fails(self):
        story = valid_story()
        story["notes"] = [{"message": "YOU DO NOT QUALIFY", "sender": "Office", "recipient": "Applicant",
            "narrative_purpose": "The rejection changes the character's plans.",
            "recipient_response": "The recipient reacts with visible disappointment.",
            "written_reply_allowed": True, "spoken_words_allowed": False}]
        self.assertTrue(any("one-way communication" in e for e in validate_story(story)))

    def test_spoken_reply_to_note_fails(self):
        story = valid_story()
        story["notes"] = [{"message": "YOU DO NOT QUALIFY", "sender": "Office", "recipient": "Applicant",
            "narrative_purpose": "The rejection changes the character's plans.",
            "recipient_response": "The recipient reacts with visible disappointment.",
            "written_reply_allowed": False, "spoken_words_allowed": True}]
        self.assertTrue(any("wordless storytelling" in e for e in validate_story(story)))

    def test_variable_shot_count_is_allowed(self):
        story = valid_story()
        story["shots"] = story["shots"][:6]
        story["shots"][-1]["end_seconds"] = 50
        story["duration_seconds"] = 50
        story["causal_chains"] = [{"id": "single-chain",
            "cause": "Rain reaches the plant through the pavement channel.",
            "visible_evidence": ["shot-01"],
            "effect": "The plant receives water and begins to recover.",
            "effect_evidence": ["shot-06"]}]
        story["ambient_continuity"][0]["coverage_shots"] = [s["shot_id"] for s in story["shots"]]
        self.assertEqual(validate_story(story), [])

    def test_ambient_continuity_is_optional(self):
        story = valid_story()
        story.pop("ambient_continuity")
        self.assertEqual(validate_story(story), [])

    def test_audio_policy_rejects_spoken_language(self):
        story = valid_story()
        story["audio_policy"] = {"spoken_words_allowed": True, "dialogue_allowed": False,
            "voiceover_allowed": False, "nonverbal_vocalisations_allowed": True,
            "muted_story_comprehension_required": True}
        self.assertTrue(any("audio_policy.spoken_words_allowed" in e for e in validate_story(story)))


if __name__ == "__main__":
    unittest.main()
