import json
import unittest

from scripts.validate_pilot_render_contract import CHANNELS, validate


class PilotRenderContractTests(unittest.TestCase):
    def setUp(self):
        self.root = """const channels = [\n""" + "".join(f"  '{c}',\n" for c in sorted(CHANNELS)) + """];\n<Composition durationInFrames={1500} fps={30} width={1080} height={1920} />\nlength: 10"""
        self.episode = "const shotDurationInSeconds = 5; const pilotDurationInFrames = 50 * 30;"
        self.storyboards = {"pilots": [
            {"channel": c, "shots": [[f"{i:02d}", f"{(i-1)*5}-{i*5}", "visual", "purpose"] for i in range(1, 11)]}
            for c in sorted(CHANNELS)
        ]}

    def test_valid_contract_passes(self):
        self.assertEqual(validate(self.root, self.episode, self.storyboards), [])

    def test_wrong_duration_fails(self):
        errors = validate(self.root.replace("1500", "1499"), self.episode, self.storyboards)
        self.assertTrue(any("1500 frames" in e for e in errors))

    def test_timeline_gap_fails(self):
        self.storyboards["pilots"][0]["shots"][3][1] = "16-20"
        errors = validate(self.root, self.episode, self.storyboards)
        self.assertTrue(any("timing is invalid" in e for e in errors))

    def test_missing_channel_fails(self):
        errors = validate(self.root.replace("  'the-unseen-connection',\n", ""), self.episode, self.storyboards)
        self.assertTrue(any("registrations" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
