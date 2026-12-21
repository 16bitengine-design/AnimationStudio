import unittest

from scripts.validate_episode_animation_prompts import validate


def sample():
    shots = [
        {"shot_id": f"shot-{i:02d}", "start_seconds": (i - 1) * 5,
         "end_seconds": i * 5, "visual_action": "A clear physical action happens."}
        for i in range(1, 3)
    ]
    story = {
        "episode_id": "sample-episode", "channel_id": "living-blueprint",
        "duration_seconds": 10, "shots": shots,
        "ambient_continuity": [{"element": "rain", "required": True}],
    }
    prompts = {
        "episode_id": "sample-episode", "channel_id": "living-blueprint",
        "status": "prompt_specification_only_generation_not_started",
        "global_contract": {
            "subject_motion_required": True,
            "camera_motion_alone_is_not_animation": True,
            "continuous_rain_required": True,
        },
        "shots": [{
            "shot_id": f"shot-{i:02d}", "time_range_seconds": f"{(i-1)*5}-{i*5}",
            "animation_prompt": "Animate the robot moving and acting.",
            "environmental_motion_prompt": "Continuous rain remains visible and never disappears.",
            "camera_prompt": "Follow the physical action.",
            "sound_effects_prompt": "Synchronised physical sound.",
            "music_prompt": "Original score.",
            "audio_mix_prompt": "Continuous ambience without gaps.",
            "generation_status": "prompt_ready_not_generated",
            "audio_generation_status": "prompt_ready_not_generated",
        } for i in range(1, 3)],
    }
    return story, prompts


class EpisodeAnimationPromptTests(unittest.TestCase):
    def test_complete_prompts_pass(self):
        story, prompts = sample()
        self.assertEqual(validate(story, prompts), [])

    def test_missing_shot_prompt_fails(self):
        story, prompts = sample()
        prompts["shots"].pop()
        self.assertTrue(any("Missing animation prompts" in e for e in validate(story, prompts)))

    def test_duplicate_prompt_fails(self):
        story, prompts = sample()
        prompts["shots"].append(dict(prompts["shots"][0]))
        self.assertTrue(any("Duplicate" in e for e in validate(story, prompts)))

    def test_wrong_timing_fails(self):
        story, prompts = sample()
        prompts["shots"][0]["time_range_seconds"] = "1-5"
        self.assertTrue(any("time range" in e for e in validate(story, prompts)))

    def test_camera_only_contract_fails(self):
        story, prompts = sample()
        prompts["global_contract"]["camera_motion_alone_is_not_animation"] = False
        self.assertTrue(any("camera-only" in e for e in validate(story, prompts)))

    def test_continuous_rain_must_be_in_each_prompt(self):
        story, prompts = sample()
        prompts["shots"][1]["environmental_motion_prompt"] = "Wind moves the canopy."
        self.assertTrue(any("continuous rain" in e for e in validate(story, prompts)))

    def test_generated_status_is_rejected(self):
        story, prompts = sample()
        prompts["shots"][0]["generation_status"] = "generated"
        self.assertTrue(any("generation status" in e for e in validate(story, prompts)))


if __name__ == "__main__":
    unittest.main()
