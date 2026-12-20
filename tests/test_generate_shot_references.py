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
        self.assertIn("Vertical portrait 9:16", prompt)

    def test_prompt_uses_visual_bible_and_art_direction(self):
        prompt = build_prompt(
            {
                "channel_id": "civilizations-of-the-impossible",
                "logline": "A glass city floats above the sea.",
                "visual_bible": {
                    "art_direction": "Painterly dimensional 2D with ornate architecture",
                    "environment": "A vast ocean city suspended beneath translucent cliffs",
                    "palette": "Deep teal, pearl, warm amber accents",
                    "lighting": "Sunbeams refracted through glass towers",
                    "materials": "Weathered brass, translucent glass, woven fabric",
                    "hero_subjects": "A tiny brass courier with a cobalt cape",
                    "continuity_anchors": "The courier always has a cobalt cape and round brass helmet",
                },
            },
            {
                "visual_action": "The courier crosses a bridge.",
                "camera": "Low-angle tracking shot",
                "continuity_notes": "Keep the cape visible.",
            },
        )
        for phrase in (
            "Painterly dimensional 2D",
            "translucent cliffs",
            "Deep teal, pearl",
            "Sunbeams refracted",
            "Weathered brass",
            "cobalt cape",
            "layered background",
            "primitive geometric placeholders",
        ):
            self.assertIn(phrase, prompt)

    def test_prompt_uses_channel_visual_language(self):
        prompt = build_prompt(
            {"channel_id": "living-blueprint", "logline": "A machine repairs itself."},
            {"visual_action": "A brass gear locks into place.", "camera": "Macro close-up"},
        )
        self.assertIn("beautifully engineered visual storytelling", prompt)
        self.assertIn("material craft", prompt)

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
