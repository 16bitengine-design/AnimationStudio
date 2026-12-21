import tempfile
import unittest
from pathlib import Path

from scripts.validate_all_scene_layers import discover


class SceneLayerDiscoveryTests(unittest.TestCase):
    def test_discovers_real_manifests_recursively(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nested = root / "episodes" / "pilot"
            nested.mkdir(parents=True)
            manifest = nested / "scene-layer-manifest.json"
            manifest.write_text("{}", encoding="utf-8")
            self.assertEqual(discover(root), [manifest])

    def test_does_not_treat_template_as_a_real_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scene-layer-manifest.template.json").write_text("{}", encoding="utf-8")
            self.assertEqual(discover(root), [])


if __name__ == "__main__":
    unittest.main()
