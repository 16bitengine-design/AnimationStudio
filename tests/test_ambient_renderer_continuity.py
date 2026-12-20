"""Regression tests for uninterrupted Paper Boat rain ambience.

These checks protect the composition-level architecture: rain is one persistent
atmosphere layer across all shots, and the generated soundtrack contains a
continuous rain bed covering the complete episode.
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
RENDERER = ROOT / "video/src/PaperBoatEpisode.tsx"
AUDIO = ROOT / "scripts/generate_paper_boat_audio.py"
STORY = ROOT / "episodes/consequence-engine/the-paper-boat-detour-01/story.json"


class AmbientContinuityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.renderer = RENDERER.read_text(encoding="utf-8")
        cls.audio = AUDIO.read_text(encoding="utf-8")

    def test_rain_layer_is_mounted_outside_shot_scene(self):
        scene_mount = self.renderer.index("<Scene shot={shot}")
        rain_mount = self.renderer.index("<Rain frame={frame}/>")
        self.assertGreater(rain_mount, scene_mount)
        self.assertEqual(self.renderer.count("<Rain frame={frame}/>"), 1)
        self.assertIn("depth=\"atmosphere\"", self.renderer)

    def test_rain_layer_has_no_shot_or_time_visibility_gate(self):
        rain_component = self.renderer.split("const Rain:", 1)[1].split(
            "const Street:", 1
        )[0]
        self.assertNotRegex(rain_component, r"opacity\s*=\s*\{[^}]*local")
        self.assertNotIn("shot >=", rain_component)
        self.assertIn("frame*layer.speedY", rain_component)

    def test_audio_rain_bed_spans_full_episode(self):
        self.assertIn("DURATION = 48.0", self.audio)
        self.assertRegex(
            self.audio,
            r"add_noise\(0,\s*DURATION,\s*0\.075",
        )
        self.assertIn("paper-boat-soundscape.wav", self.renderer)
        self.assertEqual(self.renderer.count("<Audio "), 1)

    def test_story_requires_rain_coverage_for_every_shot(self):
        import json

        story = json.loads(STORY.read_text(encoding="utf-8"))
        rain = next(
            item for item in story["ambient_continuity"]
            if item["element"] == "rainfall"
        )
        self.assertTrue(rain["required"])
        self.assertEqual(
            rain["coverage_shots"],
            [shot["shot_id"] for shot in story["shots"]],
        )


if __name__ == "__main__":
    unittest.main()
