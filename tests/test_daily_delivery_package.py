import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "package_daily_delivery.py"
SPEC = importlib.util.spec_from_file_location("package_daily_delivery", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class DailyDeliveryPackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.video = MODULE.ROOT / "out" / "test-video.mp4"
        self.thumbnail = MODULE.ROOT / "out" / "test-thumbnail.jpg"
        self.video.parent.mkdir(exist_ok=True)
        self.video.write_bytes(b"mocked video bytes")
        Image.new("RGB", (1080, 1920), (40, 50, 60)).save(self.thumbnail, format="JPEG")
        probe = {
            "streams": [{
                "codec_type": "video", "codec_name": "h264",
                "width": 1080, "height": 1920, "avg_frame_rate": "30/1",
            }],
            "format": {"duration": "50.000"},
        }
        self.probe_patch = patch.object(
            MODULE.subprocess, "run",
            return_value=type("ProbeResult", (), {"stdout": __import__("json").dumps(probe)})(),
        )
        self.probe_patch.start()
        self.addCleanup(self.probe_patch.stop)
        self.addCleanup(lambda: self.video.unlink(missing_ok=True))
        self.addCleanup(lambda: self.thumbnail.unlink(missing_ok=True))

    def episode(self, channel):
        title = "The Domino That Stopped a Flood"
        return {
            "target_channel_id": channel,
            "target_channel_name": MODULE.CHANNEL_NAMES[channel],
            "status": "ready",
            "technical_qa": "passed",
            "creative_qa": "passed",
            "title": title,
            "description": "A Domino Stopped a Flood after a chain reaction saved the town.",
            "hashtags": ["#Domino", "#Stopped", "#Flood", "#VisualStory"],
            "comment": "Which small action would you have taken?",
            "video_file": "out/test-video.mp4",
            "thumbnail_file": "out/test-thumbnail.jpg",
        }

    def test_three_distinct_ready_episodes_pass(self):
        data = {
            "delivery_status": "ready",
            "production_date": "2026-12-20",
            "episodes": [self.episode(c) for c in list(MODULE.CHANNEL_NAMES)[:3]],
        }
        self.assertEqual(MODULE.validate_manifest(data), [])

    def test_placeholder_mp4_is_blocked_when_ffprobe_fails(self):
        self.probe_patch.stop()
        with patch.object(MODULE.subprocess, "run", side_effect=FileNotFoundError("ffprobe missing")):
            data = {
                "delivery_status": "ready",
                "production_date": "2026-12-20",
                "episodes": [self.episode(c) for c in list(MODULE.CHANNEL_NAMES)[:3]],
            }
            errors = MODULE.validate_manifest(data)
        self.probe_patch.start()
        self.assertTrue(any("ffprobe could not verify" in error for error in errors))

    def test_unapproved_episode_is_blocked(self):
        data = {
            "delivery_status": "ready",
            "production_date": "2026-12-20",
            "episodes": [self.episode(c) for c in list(MODULE.CHANNEL_NAMES)[:3]],
        }
        data["episodes"][0]["creative_qa"] = "pending"
        self.assertTrue(any("creative QA" in e for e in MODULE.validate_manifest(data)))

    def test_duplicate_channel_is_blocked(self):
        channel = list(MODULE.CHANNEL_NAMES)[0]
        data = {
            "delivery_status": "ready",
            "production_date": "2026-12-20",
            "episodes": [self.episode(channel) for _ in range(3)],
        }
        self.assertTrue(any("duplicate channel" in e for e in MODULE.validate_manifest(data)))

    def test_package_contains_channel_and_upload_materials(self):
        data = {
            "delivery_status": "ready",
            "production_date": "2026-12-20",
            "episodes": [self.episode(c) for c in list(MODULE.CHANNEL_NAMES)[:3]],
        }
        output = Path(self.temp.name) / "daily.zip"
        MODULE.package(data, output)
        import zipfile
        with zipfile.ZipFile(output) as archive:
            names = archive.namelist()
        self.assertIn("01_consequence-engine/video.mp4", names)
        self.assertIn("01_consequence-engine/thumbnail.jpg", names)
        self.assertIn("01_consequence-engine/upload-metadata.json", names)
        self.assertIn("01_consequence-engine/comment.txt", names)
        self.assertIn("README.txt", names)


if __name__ == "__main__":
    unittest.main()
