import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_inspection_pilots", ROOT / "scripts" / "validate_inspection_pilots.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class InspectionPilotValidationTests(unittest.TestCase):
    def setUp(self):
        import json
        self.data = json.loads((ROOT / "production" / "inspection-pilot-storyboards.json").read_text())

    def test_committed_pilot_slate_is_valid(self):
        self.assertEqual(MODULE.validate(self.data), [])

    def test_rejects_missing_shot(self):
        self.data["pilots"][0]["shots"].pop()
        self.assertTrue(any("expected exactly 10 shots" in e for e in MODULE.validate(self.data)))

    def test_rejects_timeline_gap(self):
        self.data["pilots"][0]["shots"][3][1] = "16-20"
        self.assertTrue(any("gap or incorrect interval" in e for e in MODULE.validate(self.data)))

    def test_rejects_duplicate_channel(self):
        self.data["pilots"][1]["channel"] = self.data["pilots"][0]["channel"]
        self.assertTrue(any("five distinct required channel pilots" in e for e in MODULE.validate(self.data)))


if __name__ == "__main__":
    unittest.main()
