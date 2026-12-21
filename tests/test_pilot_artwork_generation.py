import unittest

from scripts.generate_inspection_pilot_artwork import HEIGHT, WIDTH, seed_for_shot


class PilotArtworkGenerationTests(unittest.TestCase):
    def test_native_artwork_dimensions_match_vertical_hd_contract(self):
        self.assertEqual((WIDTH, HEIGHT), (1080, 1920))

    def test_shot_seeds_are_stable_and_distinct(self):
        first = seed_for_shot(24122026, "consequence-engine", "01")
        self.assertEqual(first, seed_for_shot(24122026, "consequence-engine", "01"))
        self.assertNotEqual(first, seed_for_shot(24122026, "consequence-engine", "02"))

    def test_channel_seeds_are_distinct(self):
        self.assertNotEqual(
            seed_for_shot(24122026, "consequence-engine", "01"),
            seed_for_shot(24122026, "feelings-have-physics", "01"),
        )


if __name__ == "__main__":
    unittest.main()
