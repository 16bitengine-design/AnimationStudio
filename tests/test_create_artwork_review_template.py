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


    def test_episode_scoped_storyboard_creates_episode_specific_template(self):
        episode = {
            "episode_id": "the-umbrella-house-rescue-01",
            "channel_id": "living-blueprint",
            "topic_id": "the-umbrella-that-built-a-house",
            "shots": [{
                "shot_id": "shot-01",
                "visual_action": "A gust flips the umbrella inside out.",
                "continuity_notes": "Cream robot; mustard umbrella; continuous diagonal rain."
            }]
        }
        image_dir = self.root / "artwork-review" / "living-blueprint" / episode["episode_id"]
        image_dir.mkdir(parents=True)
        image = image_dir / "shot-01.jpg"
        image.write_bytes(b"episode artwork")
        manifest = {"assets": [{
            "episode_id": episode["episode_id"], "channel": "living-blueprint",
            "shot_id": "01", "file": f"living-blueprint/{episode['episode_id']}/shot-01.jpg",
            "sha256": hashlib.sha256(image.read_bytes()).hexdigest()
        }]}
        result = MODULE.build(manifest, "living-blueprint", self.root, episode, episode["episode_id"])
        review = result["reviews"][0]
        self.assertEqual(review["episode_id"], episode["episode_id"])
        self.assertEqual(review["storyboard_action"], episode["shots"][0]["visual_action"])
        self.assertEqual(review["storyboard_visual_requirement"], episode["shots"][0]["continuity_notes"])
        self.assertEqual(review["final_status"], "pending_review")

    def test_episode_template_rejects_wrong_episode_assets(self):
        episode = {
            "episode_id": "episode-a", "channel_id": "living-blueprint",
            "shots": [{"shot_id": "shot-01", "visual_action": "Action", "continuity_notes": "Continuity"}]
        }
        with self.assertRaises(ValueError):
            MODULE.build({"assets": []}, "living-blueprint", self.root, episode, "episode-b")


if __name__ == "__main__":
    unittest.main()
