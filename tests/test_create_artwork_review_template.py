import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "create_artwork_review_template.py"
SPEC = importlib.util.spec_from_file_location("create_artwork_review_template", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class ReviewTemplateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "artwork-review" / "consequence-engine").mkdir(parents=True)
        self.image = self.root / "artwork-review" / "consequence-engine" / "shot-01.jpg"
        self.image.write_bytes(b"test artwork")
        self.story = {"pilots": [{
            "channel": "consequence-engine",
            "title": "The Domino That Stopped a Flood",
            "shots": [["01", "0-5", "A domino stands beside rising water.", "Show water and domino clearly."]]
        }]}
        self.manifest = {"assets": [{
            "channel": "consequence-engine", "shot_id": "01",
            "file": "consequence-engine/shot-01.jpg",
            "sha256": hashlib.sha256(self.image.read_bytes()).hexdigest()
        }]}

    def test_partial_batch_creates_unapproved_template_with_exact_brief(self):
        result = MODULE.build(self.manifest, "consequence-engine", self.root, self.story)
        self.assertEqual(result["status"], "template_only_not_approved")
        self.assertEqual(len(result["reviews"]), 1)
        review = result["reviews"][0]
        self.assertEqual(review["storyboard_action"], "A domino stands beside rising water.")
        self.assertEqual(review["storyboard_visual_requirement"], "Show water and domino clearly.")
        self.assertEqual(review["final_status"], "pending_review")
        self.assertTrue(all(value == "pending" for p in review["passes"] for value in p["checks"].values()))

    def test_duplicate_shot_ids_are_rejected(self):
        self.manifest["assets"].append(dict(self.manifest["assets"][0]))
        with self.assertRaises(ValueError):
            MODULE.build(self.manifest, "consequence-engine", self.root, self.story)

    def test_unknown_shot_id_is_rejected(self):
        self.manifest["assets"][0]["shot_id"] = "11"
        with self.assertRaises(ValueError):
            MODULE.build(self.manifest, "consequence-engine", self.root, self.story)

    def test_changed_asset_hash_is_rejected(self):
        self.image.write_bytes(b"changed artwork")
        with self.assertRaises(ValueError):
            MODULE.build(self.manifest, "consequence-engine", self.root, self.story)

    def test_missing_storyboard_requirement_is_rejected(self):
        self.story["pilots"][0]["shots"][0][3] = ""
        with self.assertRaises(ValueError):
            MODULE.build(self.manifest, "consequence-engine", self.root, self.story)


if __name__ == "__main__":
    unittest.main()
