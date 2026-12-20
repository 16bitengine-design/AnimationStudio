import unittest
from scripts.generate_shot_references import build_prompt, image_extension, slug


class ShotReferenceTests(unittest.TestCase):
    def test_prompt_uses_story_and_shot_details(self):
        prompt = build_prompt(
            {"logline": "A glass city floats above the sea."},
            {
                "visual_action": "A tower folds its wings.",
                "camera": "Low-angle wide shot",
                "transition": "Hard cut",
                "continuity_notes": "Keep the red beacon on the left.",
            },
        )
        self.assertIn("glass city", prompt)
        self.assertIn("tower folds its wings", prompt)
        self.assertIn("Low-angle wide shot", prompt)
        self.assertIn("red beacon on the left", prompt)
        self.assertIn("vertical 9:16", prompt)

    def test_shot_filename_slug_is_safe(self):
        self.assertEqual(slug("Shot 01 / Rain & Boat"), "shot-01-rain-boat")

    def test_image_types_are_detected_by_signature(self):
        self.assertEqual(image_extension("image/jpeg", b"\xff\xd8\xffdata"), ".jpg")
        self.assertEqual(image_extension("image/png", b"\x89PNG\r\n\x1a\ndata"), ".png")
        self.assertEqual(image_extension("image/webp", b"RIFFxxxxWEBPdata"), ".webp")

    def test_non_image_response_is_rejected(self):
        with self.assertRaises(ValueError):
            image_extension("text/html", b"<html>rate limited</html>")


if __name__ == "__main__":
    unittest.main()
