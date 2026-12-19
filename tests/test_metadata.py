import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "validate_metadata.py"
SPEC = importlib.util.spec_from_file_location("validate_metadata", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class MetadataValidationTests(unittest.TestCase):
    def test_three_shared_meaningful_words_pass(self):
        passed, shared = MODULE.validate(
            "Tiny Robot Saves Garden",
            "A tiny robot saves a garden after a storm.",
            ["#Tiny", "#Robot", "#Saves", "#Garden", "#RobotSavesGarden"],
        )
        self.assertTrue(passed)
        self.assertGreaterEqual(len(shared), 3)

    def test_repeated_word_does_not_count_three_times(self):
        passed, shared = MODULE.validate(
            "Robot Robot Robot",
            "Robot helps the garden.",
            ["#Robot"],
        )
        self.assertFalse(passed)
        self.assertEqual(shared, {"robot"})

    def test_generic_words_are_ignored(self):
        passed, _ = MODULE.validate(
            "The best video",
            "Watch the video",
            ["#Video", "#TheBest"],
        )
        self.assertFalse(passed)


if __name__ == "__main__":
    unittest.main()
