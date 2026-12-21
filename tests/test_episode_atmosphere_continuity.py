"""Architecture regression tests for uninterrupted episode-level atmosphere."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
EPISODE = (ROOT / "video/src/SceneEpisode.tsx").read_text(encoding="utf-8")
MOTION = (ROOT / "video/src/MotionLayer.tsx").read_text(encoding="utf-8")


class EpisodeAtmosphereContinuityTests(unittest.TestCase):
    def test_atmosphere_is_rendered_outside_the_shot_series(self):
        series_close = EPISODE.index("</Series>")
        ambient_map = EPISODE.index("{ambientLayers.map")
        self.assertGreater(ambient_map, series_close)

    def test_ambient_motion_spans_the_entire_episode_frame_range(self):
        self.assertIn("const durationInFrames = shots.length * 150", EPISODE)
        self.assertIn("validateMotionKeyframes(layer.motion_keyframes, durationInFrames - 1)", EPISODE)
        self.assertIn("maxFrame={durationInFrames - 1}", EPISODE)

    def test_ambient_layers_must_be_real_animated_environment_layers(self):
        self.assertIn("layer.role !== 'environment' && layer.role !== 'foreground'", EPISODE)
        self.assertIn("requires continuous authored keyframes", EPISODE)
        self.assertIn("if (!layer.motion_keyframes)", EPISODE)

    def test_ambient_timeline_must_cover_first_and_last_episode_frames(self):
        self.assertIn("layer.motion_keyframes[0].frame !== 0", EPISODE)
        self.assertIn("layer.motion_keyframes[layer.motion_keyframes.length - 1].frame !== durationInFrames - 1", EPISODE)
        self.assertIn("must cover every frame from 0 through", EPISODE)

    def test_ambient_layers_must_have_real_motion_not_static_overlays(self):
        self.assertIn("const hasActualMovement = layer.motion_keyframes.slice(1).some", EPISODE)
        self.assertIn("must contain real animated movement, not a static overlay", EPISODE)

    def test_motion_validator_supports_both_shot_and_episode_ranges(self):
        self.assertIn("maxFrame = 149", MOTION)
        self.assertIn("keyframes: MotionKeyframe[]", MOTION)
        self.assertIn("maxFrame?: number", MOTION)


if __name__ == "__main__":
    unittest.main()
