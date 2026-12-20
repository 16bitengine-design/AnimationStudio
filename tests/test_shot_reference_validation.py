import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.validate_shot_references import validate


class ShotReferenceValidationTests(unittest.TestCase):
    def _fixture(self, root: Path, duplicate: bool):
        story = {"shots": [{"shot_id": "shot-01"}, {"shot_id": "shot-02"}]}
        files = []
        for index in range(2):
            name = f"shot-{index + 1:02d}.png"
            image = Image.new("RGB", (432, 768), (30, 60, 90) if duplicate or index == 0 else (210, 180, 140))
            image.save(root / name)
            files.append({"shot_id": f"shot-{index + 1:02d}", "file": name})
        (root / "story.json").write_text(json.dumps(story), encoding="utf-8")
        (root / "manifest.json").write_text(json.dumps({"references": files}), encoding="utf-8")
        return root / "story.json", root / "manifest.json"

    def test_accepts_distinct_images_for_all_shots(self):
        with tempfile.TemporaryDirectory() as directory:
            story, manifest = self._fixture(Path(directory), duplicate=False)
            self.assertEqual(validate(story, manifest), [])

    def test_rejects_near_duplicate_images(self):
        with tempfile.TemporaryDirectory() as directory:
            story, manifest = self._fixture(Path(directory), duplicate=True)
            errors = validate(story, manifest)
            self.assertTrue(any("near-duplicate" in error for error in errors))

    def test_rejects_missing_shot_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            story, manifest = self._fixture(Path(directory), duplicate=False)
            data = json.loads(manifest.read_text())
            data["references"].pop()
            manifest.write_text(json.dumps(data))
            self.assertTrue(any("exactly one image" in error for error in validate(story, manifest)))


if __name__ == "__main__":
    unittest.main()
