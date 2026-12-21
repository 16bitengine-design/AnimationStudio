import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

from scripts.run_sam_segmentation_experiment import parse_points, process_image


class SamSegmentationExperimentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "source.jpg"
        self.prompts = self.root / "prompts.json"
        self.output = self.root / "out"
        Image.new("RGB", (120, 160), (40, 80, 120)).save(self.source)
        self.prompts.write_text(json.dumps({
            "object_id": "wooden-domino",
            "positive": [[60, 80]],
            "negative": [[5, 5]],
        }), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def fake_session_factory(self, model, **kwargs):
        self.assertEqual(model, "sam")
        self.assertIs(kwargs.get("sam_quant"), True)
        return object()

    def fake_remove(self, source, **kwargs):
        self.assertIs(kwargs.get("only_mask"), True)
        self.assertIs(kwargs.get("sam_quant"), True)
        self.assertEqual(kwargs["sam_prompt"][0]["data"], [60, 80])
        mask = Image.new("L", source.size, 0)
        ImageDraw.Draw(mask).ellipse((30, 40, 90, 120), fill=255)
        return mask

    def test_creates_separate_mask_cutout_preview_and_unapproved_manifest(self):
        result = process_image(
            self.source, self.prompts, self.output,
            session_factory=self.fake_session_factory,
            remove_fn=self.fake_remove,
        )
        self.assertEqual(result["status"], "generated_pending_human_review_not_production_approved")
        self.assertFalse(result["commercial_use"])
        self.assertFalse(result["rights_reviewed"])
        self.assertFalse(result["background_reconstructed"])
        self.assertFalse(result["consumed_by_renderer"])
        self.assertGreater(result["mask"]["visible_fraction"], 0)
        self.assertGreater(result["mask"]["opaque_fraction"], 0)
        self.assertEqual(result["mask"]["foreground_bbox_pixels"], [30, 40, 91, 121])
        self.assertIn("foreground_bbox_fraction_of_frame", result["mask"])
        self.assertIsInstance(result["mask"]["diagnostic_warnings"], list)
        self.assertTrue((self.output / "wooden-domino-mask.png").is_file())
        self.assertTrue((self.output / "wooden-domino-cutout.png").is_file())
        self.assertTrue((self.output / "wooden-domino-checkerboard-preview.jpg").is_file())
        with Image.open(self.output / "wooden-domino-cutout.png") as cutout:
            self.assertEqual(cutout.mode, "RGBA")
            self.assertEqual(cutout.size, (120, 160))
            self.assertGreater(cutout.getchannel("A").getbbox()[2], 0)

    def test_rejects_out_of_bounds_prompt_points(self):
        self.prompts.write_text(json.dumps({
            "object_id": "object", "positive": [[120, 80]], "negative": [],
        }), encoding="utf-8")
        with Image.open(self.source) as image:
            with self.assertRaisesRegex(ValueError, "outside image bounds"):
                parse_points(self.prompts, image.size)

    def test_rejects_non_object_json_root(self):
        self.prompts.write_text(json.dumps([{"object_id": "object"}]), encoding="utf-8")
        with Image.open(self.source) as image:
            with self.assertRaisesRegex(ValueError, "root must be an object"):
                parse_points(self.prompts, image.size)

    def test_rejects_boolean_coordinates(self):
        self.prompts.write_text(json.dumps({
            "object_id": "object", "positive": [[True, 80]], "negative": [],
        }), encoding="utf-8")
        with Image.open(self.source) as image:
            with self.assertRaisesRegex(ValueError, "finite integers"):
                parse_points(self.prompts, image.size)

    def test_rejects_fractional_coordinates_instead_of_truncating(self):
        self.prompts.write_text(json.dumps({
            "object_id": "object", "positive": [[60.5, 80]], "negative": [],
        }), encoding="utf-8")
        with Image.open(self.source) as image:
            with self.assertRaisesRegex(ValueError, "finite integers"):
                parse_points(self.prompts, image.size)

    def test_rejects_non_finite_coordinates(self):
        self.prompts.write_text('{"object_id":"object","positive":[[NaN,80]],"negative":[]}', encoding="utf-8")
        with Image.open(self.source) as image:
            with self.assertRaisesRegex(ValueError, "finite integers"):
                parse_points(self.prompts, image.size)

    def test_rejects_unsafe_object_identifier(self):
        self.prompts.write_text(json.dumps({
            "object_id": "../escape", "positive": [[60, 80]], "negative": [],
        }), encoding="utf-8")
        with Image.open(self.source) as image:
            with self.assertRaisesRegex(ValueError, "safe lowercase filename slug"):
                parse_points(self.prompts, image.size)

    def test_rejects_missing_positive_prompt(self):
        self.prompts.write_text(json.dumps({
            "object_id": "object", "positive": [], "negative": [[2, 2]],
        }), encoding="utf-8")
        with Image.open(self.source) as image:
            with self.assertRaisesRegex(ValueError, "positive point"):
                parse_points(self.prompts, image.size)

    def test_rejects_full_frame_mask(self):
        def full_mask(source, **kwargs):
            return Image.new("L", source.size, 255)

        with self.assertRaisesRegex(ValueError, "empty or full-frame mask"):
            process_image(
                self.source, self.prompts, self.output,
                session_factory=self.fake_session_factory,
                remove_fn=full_mask,
            )


if __name__ == "__main__":
    unittest.main()
