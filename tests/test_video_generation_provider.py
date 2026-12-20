import json
import unittest
from pathlib import Path
from scripts.validate_video_generation_provider import validate


class VideoGenerationProviderTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "production" / "video-generation-provider.json"
        self.config = json.loads(path.read_text(encoding="utf-8"))

    def test_committed_provider_decision_is_safe(self):
        self.assertEqual(validate(self.config), [])

    def test_cannot_enable_generation_without_provider(self):
        self.config["generation_enabled"] = True
        self.assertTrue(any("without a selected provider" in e for e in validate(self.config)))

    def test_paid_fallback_is_rejected(self):
        self.config["no_paid_fallback"] = False
        self.assertTrue(any("paid fallback" in e for e in validate(self.config)))

    def test_noncommercial_candidate_cannot_be_approved_implicitly(self):
        candidate = self.config["evaluated_candidates"][1]
        candidate["production_approved"] = True
        self.assertTrue(any("unselected candidate" in e for e in validate(self.config)))

    def test_selected_provider_must_be_approved(self):
        self.config["provider"] = {"id": "huggingface-lightricks-ltx-2.5-zerogpu"}
        self.config["generation_enabled"] = True
        self.config["status"] = "ready"
        self.assertTrue(any("production-approved candidate" in e for e in validate(self.config)))


if __name__ == "__main__":
    unittest.main()
