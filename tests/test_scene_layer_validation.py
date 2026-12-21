import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.validate_scene_layers import validate


class SceneLayerValidationTests(unittest.TestCase):
    def _manifest(self, root: Path) -> Path:
        layers = []
        for index, (layer_id, role) in enumerate((("bg", "background"), ("hero", "subject"), ("rain", "environment"))):
            path = root / f"{layer_id}.png"
            image = Image.new("RGBA", (1080, 1920), (20 + index * 30, 30, 40, 255))
            if role != "background":
                image = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
                for y in range(50):
                    for x in range(50):
                        image.putpixel((x, y), (20 + index * 30, 30, 40, 255))
            image.save(path)
            layers.append({
                "layer_id": layer_id, "role": role, "file": path.name,
                "alpha_required": role != "background",
                "motion_channels": ["position"],
                "motion_keyframes": [{"frame": 0, "x": 0, "y": 0}, {"frame": 149, "x": 24, "y": 12}],
                "animation_prompt": "The layer performs a visible physical movement with clear timing.",
                "source_url": "https://example.org/asset", "creator": "Original creator",
                "license": "CC0-1.0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
                "commercial_use": True, "rights_reviewed": True,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            })
        manifest = {
            "status": "assets_created", "production_ready": True, "episode_id": "test-episode",
            "shot_id": "01", "duration_seconds": 5,
            "composition": {"width": 1080, "height": 1920, "fps": 30}, "layers": layers,
            "camera_prompt": "Track the moving subject without hiding its action.",
            "audio_prompt": "Synchronize rain and contact sounds with the visible movement.",
        }
        target = root / "manifest.json"
        target.write_text(json.dumps(manifest), encoding="utf-8")
        return target

    def test_transformed_layer_bounds_must_stay_inside_composition(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            subject["motion_keyframes"][-1]["x"] = -700
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("visible layer bounds leave" in e for e in validate(target)))

    def test_intentional_edge_bleed_must_be_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            subject["motion_keyframes"][-1]["x"] = -700
            subject["intentional_bleed"] = True
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertFalse(any("visible layer bounds leave" in e for e in validate(target)))

    def test_valid_independent_layers_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(validate(self._manifest(Path(tmp))), [])

    def test_episode_id_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            data.pop("episode_id")
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("episode_id is required" in e for e in validate(target)))

    def test_composition_must_match_render_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            data["composition"]["fps"] = 24
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("composition.fps must be 30" in e for e in validate(target)))

    def test_composition_metadata_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            data.pop("composition")
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("composition must declare" in e for e in validate(target)))

    def test_static_background_is_allowed_when_other_layers_move(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            background = next(x for x in data["layers"] if x["role"] == "background")
            background.pop("motion_keyframes")
            background.pop("motion_channels")
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(validate(target), [])

    def test_subject_motion_must_change_at_least_one_channel(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            subject["motion_keyframes"] = [
                {"frame": 0, "x": 0, "y": 0},
                {"frame": 149, "x": 0, "y": 0},
            ]
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("static tracks are not animation" in e for e in validate(target)))

    def test_declared_rotation_channel_must_change_rotation_keyframes(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            subject["motion_channels"] = ["rotation"]
            subject["motion_keyframes"] = [
                {"frame": 0, "x": 0, "y": 0, "rotation": 0},
                {"frame": 149, "x": 24, "y": 12, "rotation": 0},
            ]
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("declared motion channel 'rotation' has no changing keyframe values" in e for e in validate(target)))

    def test_position_channel_must_change_position_not_opacity(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            subject["motion_keyframes"] = [
                {"frame": 0, "x": 0, "y": 0, "opacity": 0.2},
                {"frame": 149, "x": 0, "y": 0, "opacity": 1},
            ]
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("declared motion channel 'position' has no changing keyframe values" in e for e in validate(target)))

    def test_deformation_channel_is_rejected_until_renderer_supports_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            subject["motion_channels"] = ["deformation_or_rig"]
            subject["motion_keyframes"] = [
                {"frame": 0, "x": 0, "y": 0, "deformation": 0},
                {"frame": 149, "x": 0, "y": 0, "deformation": 1},
            ]
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("only supported channels" in e for e in validate(target)))

    def test_fractional_keyframe_index_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            subject["motion_keyframes"][1]["frame"] = 12.5
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("whole-number frame index" in e for e in validate(target)))

    def test_keyframes_cannot_reference_frame_150(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            subject["motion_keyframes"][-1]["frame"] = 150
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("within the five-second shot" in e for e in validate(target)))

    def test_missing_keyframe_frame_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            del subject["motion_keyframes"][1]["frame"]
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any(".frame is required" in e for e in validate(target)))

    def test_unsupported_motion_channel_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            subject["motion_channels"] = ["camera_zoom"]
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("only supported channels" in e for e in validate(target)))


    def test_checked_in_template_uses_supported_motion_and_valid_frame_bounds(self):
        template_path = Path("production/scene-layer-manifest.template.json")
        data = json.loads(template_path.read_text(encoding="utf-8"))
        allowed = {"position", "rotation", "scale", "opacity"}
        for layer in data["layers"]:
            for channel in layer["motion_channels"]:
                self.assertIn(channel, allowed)
            for keyframe in layer["motion_keyframes"]:
                self.assertGreaterEqual(keyframe["frame"], 0)
                self.assertLessEqual(keyframe["frame"], 149)

    def test_template_is_never_accepted_as_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "manifest.json"
            target.write_text(json.dumps({"status": "template_not_assets"}), encoding="utf-8")
            self.assertTrue(any("Template manifests" in e for e in validate(target)))

    def test_camera_only_or_missing_subject_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            next(x for x in data["layers"] if x["role"] == "subject")["role"] = "foreground"
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("subject or story-critical prop" in e for e in validate(target)))

    def test_non_background_alpha_is_required_even_when_manifest_flag_is_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            subject["alpha_required"] = False
            image_path = target.parent / subject["file"]
            Image.new("RGB", (1080, 1920), (200, 100, 50)).save(image_path)
            subject["sha256"] = hashlib.sha256(image_path.read_bytes()).hexdigest()
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("must preserve an alpha channel" in e for e in validate(target)))

    def test_single_transparent_pixel_is_not_meaningful_separation(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            image_path = target.parent / subject["file"]
            image = Image.new("RGBA", (1080, 1920), (200, 100, 50, 255))
            image.putpixel((0, 0), (0, 0, 0, 0))
            image.save(image_path)
            subject["sha256"] = hashlib.sha256(image_path.read_bytes()).hexdigest()
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("transparent alpha coverage is below" in e for e in validate(target)))

    def test_one_visible_pixel_is_not_a_meaningful_layer(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            image_path = target.parent / subject["file"]
            image = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
            image.putpixel((0, 0), (200, 100, 50, 255))
            image.save(image_path)
            subject["sha256"] = hashlib.sha256(image_path.read_bytes()).hexdigest()
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("visible alpha coverage is below" in e for e in validate(target)))

    def test_fully_opaque_alpha_does_not_count_as_separation(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            subject = next(x for x in data["layers"] if x["role"] == "subject")
            image_path = target.parent / subject["file"]
            Image.new("RGBA", (1080, 1920), (200, 100, 50, 255)).save(image_path)
            subject["sha256"] = hashlib.sha256(image_path.read_bytes()).hexdigest()
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("transparent alpha coverage is below" in e for e in validate(target)))

    def test_duplicate_layer_content_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            first, second = data["layers"][:2]
            source = target.parent / first["file"]
            duplicate = target.parent / second["file"]
            duplicate.write_bytes(source.read_bytes())
            second["sha256"] = hashlib.sha256(duplicate.read_bytes()).hexdigest()
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("duplicate image content" in e for e in validate(target)))

    def test_unreviewed_rights_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self._manifest(Path(tmp))
            data = json.loads(target.read_text())
            data["layers"][1]["rights_reviewed"] = False
            target.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("rights review" in e for e in validate(target)))


if __name__ == "__main__":
    unittest.main()
