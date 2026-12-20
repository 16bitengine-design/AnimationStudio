import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.validate_production_artwork import validate


class ProductionArtworkGateTests(unittest.TestCase):
    def _fixture(self, root: Path, integrated: bool):
        story = {"shots": [{"shot_id": "shot-01"}, {"shot_id": "shot-02"}]}
        artwork = []
        renderer_lines = []
        if integrated:
            for index in range(2):
                filename = f"shot-{index + 1:02d}.png"
                Image.new("RGB", (432, 768), (30 + index * 80, 60, 90)).save(root / filename)
                digest = hashlib.sha256((root / filename).read_bytes()).hexdigest()
                artwork.append({
                    "shot_id": f"shot-{index + 1:02d}",
                    "file": filename,
                    "renderer_asset_path": filename,
                    "consumed_by_renderer": True,
                    "source_url": f"https://assets.example.test/{filename}",
                    "creator": "Test creator",
                    "license": "CC0-1.0",
                    "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
                    "commercial_use": True,
                    "rights_reviewed": True,
                    "sha256": digest,
                })
                renderer_lines.append(f"staticFile('{filename}')")
        manifest = {
            "production_artwork_status": "approved_and_integrated" if integrated else "not_implemented",
            "production_artwork": artwork,
            "references": [{"shot_id": "shot-01", "file": "reference.png"}],
        }
        story_path = root / "story.json"
        manifest_path = root / "manifest.json"
        renderer_path = root / "Renderer.tsx"
        story_path.write_text(json.dumps(story), encoding="utf-8")
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        renderer_path.write_text("\n".join(renderer_lines), encoding="utf-8")
        return story_path, manifest_path, renderer_path

    def test_blocks_missing_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = self._fixture(Path(directory), integrated=True)
            manifest = json.loads(paths[1].read_text(encoding="utf-8"))
            del manifest["production_artwork"][0]["license_url"]
            paths[1].write_text(json.dumps(manifest), encoding="utf-8")
            errors = validate(*paths)
            self.assertTrue(any("license_url" in error for error in errors))

    def test_blocks_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = self._fixture(Path(directory), integrated=True)
            manifest = json.loads(paths[1].read_text(encoding="utf-8"))
            manifest["production_artwork"][0]["sha256"] = "0" * 64
            paths[1].write_text(json.dumps(manifest), encoding="utf-8")
            errors = validate(*paths)
            self.assertTrue(any("SHA-256" in error for error in errors))

    def test_blocks_reference_only_assets(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = self._fixture(Path(directory), integrated=False)
            errors = validate(*paths)
            self.assertTrue(any("reference-only" in error for error in errors))

    def test_accepts_assets_loaded_by_renderer_for_every_shot(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = self._fixture(Path(directory), integrated=True)
            self.assertEqual(validate(*paths), [])


if __name__ == "__main__":
    unittest.main()
