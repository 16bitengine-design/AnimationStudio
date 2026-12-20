import json
import unittest
from scripts.validate_inspection_pilot_animation_prompts import validate


class AnimationPromptValidationTests(unittest.TestCase):
    def setUp(self):
        self.story = {"pilots": [{"channel": "x", "shots": [["01", "0-5", "A figure walks.", "Continuity."]]}]}
        self.entry = {
            "channel": "x", "shot_id": "01", "time_range_seconds": "0-5",
            "animation_prompt": "Animate the figure walking with actual motion.",
            "environmental_motion_prompt": "Move the leaves.",
            "camera_prompt": "Track the figure.",
            "sound_effects_prompt": "Footsteps.",
            "music_prompt": "Original soft music.",
            "audio_mix_prompt": "Mix cleanly.",
            "continuity_requirements": "Keep the same figure.",
            "previous_shot_link": "Start here.",
            "next_shot_link": "End there.",
            "generation_status": "prompt_ready_not_generated",
            "audio_generation_status": "prompt_ready_not_generated",
        }
        self.prompts = {
            "generation_contract": {
                "each_image_gets_its_own_video_prompt": True,
                "each_shot_gets_its_own_sound_effects_and_music_prompts": True,
                "parallax_or_camera_motion_alone_is_not_animation": True,
            },
            "shots": [self.entry],
        }

    def test_complete_shot_prompt_passes(self):
        self.assertEqual(validate(self.story, self.prompts), [])

    def test_missing_music_prompt_fails(self):
        self.entry["music_prompt"] = ""
        self.assertTrue(any("music_prompt" in e for e in validate(self.story, self.prompts)))

    def test_camera_only_contract_fails(self):
        self.prompts["generation_contract"]["parallax_or_camera_motion_alone_is_not_animation"] = False
        self.assertTrue(any("camera-only" in e for e in validate(self.story, self.prompts)))

    def test_generated_status_cannot_be_claimed_by_prompt_manifest(self):
        self.entry["generation_status"] = "generated"
        self.assertTrue(any("generation status" in e for e in validate(self.story, self.prompts)))


if __name__ == "__main__":
    unittest.main()
