import unittest
from pathlib import Path
from scripts.validate_atmosphere_continuity_render import validate

class AtmospherePixelRegressionTests(unittest.TestCase):
    def test_missing_video_fails(self):
        self.assertTrue(validate(Path("missing-atmosphere-test.mp4")))

if __name__ == "__main__":
    unittest.main()
