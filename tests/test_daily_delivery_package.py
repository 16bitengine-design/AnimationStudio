import importlib.util
import hashlib
import json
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
        self.review_files = []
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
        digest = hashlib.sha256(self.video.read_bytes()).hexdigest()
        pass_ids = MODULE.validate_artwork_review.__globals__["PASS_IDS"]
        scores = ["story_action_clarity", "object_accuracy", "detail_and_edge_quality", "lighting_and_color", "composition_and_phone_readability", "anatomy_and_physical_coherence", "continuity"]
        reviews = []
        artwork_paths = []
        for shot in range(1, 11):
            artwork_path = MODULE.ROOT / "out" / f"test-artwork-{channel}-{shot:02d}.jpg"
            Image.new("RGB", (1080, 1920), (shot * 10, 50, 60)).save(artwork_path, format="JPEG")
            artwork_paths.append(artwork_path)
            artwork_digest = hashlib.sha256(artwork_path.read_bytes()).hexdigest()
            reviews.append({
                "channel": channel, "episode_id": f"test-{channel}", "shot_id": f"{shot:02d}", "file": str(artwork_path.relative_to(MODULE.ROOT)), "sha256": artwork_digest,
                "passes": [{"pass_id": pid, "reviewer": "reviewer", "reviewed_at_utc": "2026-12-20T10:00:00Z",
                    "file_sha256": artwork_digest, "checks": {key: "pass" for key in MODULE.validate_artwork_review.__globals__["PASS_CHECKS"][pid]},
                    "scores": {key: 4 for key in scores}, "critical_defects": [], "findings": "Checked."} for pid in pass_ids],
                "rights_review": {"reviewed": True, "commercial_use_approved": True, "licence_evidence": "test evidence"},
                "final_status": "approved"
            })
        review_path = MODULE.ROOT / "out" / f"test-review-{channel}.json"
        review_path.write_text(json.dumps({"reviews": reviews}), encoding="utf-8")
        self.review_files.append(review_path)
        for artwork_path in artwork_paths:
            self.addCleanup(lambda path=artwork_path: path.unlink(missing_ok=True))
        self.addCleanup(lambda path=review_path: path.unlink(missing_ok=True))
        story_path = MODULE.ROOT / "out" / f"test-story-{channel}.json"
        story = {"episode_id": f"test-{channel}", "channel_id": channel, "logline": "A distinct test premise.",
                 "beats": [{"name": "moment", "visual_action": "A test action."}],
                 "shots": [{"visual_action": "A test action.", "camera": "close view", "transition": "cut"}],
                 "causal_chains": [], "visual_bible": {"art_direction": "test"}}
        story_path.write_text(json.dumps(story), encoding="utf-8")
        self.addCleanup(lambda path=story_path: path.unlink(missing_ok=True))
        from scripts.compare_episode_history import compare, load_history
        comparison_path = MODULE.ROOT / "out" / f"test-comparison-{channel}.json"
        comparison = compare({**story, "_source_path": str(story_path.resolve())}, load_history(MODULE.ROOT / "episodes"))
        comparison_path.write_text(json.dumps(comparison), encoding="utf-8")
        self.addCleanup(lambda path=comparison_path: path.unlink(missing_ok=True))
        score_names = MODULE.validate_episode_originality.__globals__["REQUIRED_SCORES"]
        originality_path = MODULE.ROOT / "out" / f"test-originality-{channel}.json"
        comparisons = comparison.get("comparisons", [])
        prior_ids = [item["episode_id"] for item in comparisons]
        same_ids = [item["episode_id"] for item in comparisons if item.get("same_channel") is True]
        cross_ids = [item["episode_id"] for item in comparisons if item.get("same_channel") is False]
        originality = {
            "closest_prior_episode_comparisons": prior_ids, "premise_and_structure_difference": "Distinct.",
            "distinctive_viewer_experience": "Clear.", "authenticity_and_internal_logic_notes": "Coherent.",
            "creative_review_scores": {name: 4 for name in score_names}, "reviewer": "Human reviewer",
            "reviewed_at_utc": "2026-12-20T10:00:00Z", "decision": "approved", "repair_notes": "None.",
            "closest_same_channel_video_comparisons": same_ids, "closest_cross_channel_video_comparisons": cross_ids,
            "pairwise_similarity_findings": [
                {"episode_id": item["episode_id"], "human_assessment": "Distinct episode concept.",
                 "substantive_difference": "Different premise and causal mechanism.",
                 "viewer_experience_difference": "Different visual progression and emotional effect.",
                 "decision": "distinct"} for item in comparisons
            ],
            "full_history_comparison_completed": True
        }
        originality_path.write_text(json.dumps(originality), encoding="utf-8")
        self.addCleanup(lambda path=originality_path: path.unlink(missing_ok=True))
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
            "artwork_review_file": f"out/test-review-{channel}.json",
            "story_file": f"out/test-story-{channel}.json",
            "originality_comparison_file": f"out/test-comparison-{channel}.json",
            "originality_review_file": f"out/test-originality-{channel}.json",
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

    def test_missing_artwork_review_is_blocked(self):
        data = {"delivery_status": "ready", "production_date": "2026-12-20", "episodes": [self.episode(c) for c in list(MODULE.CHANNEL_NAMES)[:3]]}
        data["episodes"][0]["artwork_review_file"] = "out/nonexistent-review.json"
        self.assertTrue(any("artwork review gate failed" in e for e in MODULE.validate_manifest(data)))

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


    def test_artwork_review_from_another_episode_is_blocked(self):
        data = {
            "delivery_status": "ready",
            "production_date": "2026-12-20",
            "episodes": [self.episode(c) for c in list(MODULE.CHANNEL_NAMES)[:3]],
        }
        review_path = MODULE.ROOT / data["episodes"][0]["artwork_review_file"]
        review_data = json.loads(review_path.read_text(encoding="utf-8"))
        review_data["reviews"][0]["episode_id"] = "different-episode"
        review_path.write_text(json.dumps(review_data), encoding="utf-8")
        errors = MODULE.validate_manifest(data)
        self.assertTrue(any("episode ID does not match the storyboard" in error for error in errors))

    def test_malformed_storyboard_is_blocked_without_crashing(self):
        data = {
            "delivery_status": "ready",
            "production_date": "2026-12-20",
            "episodes": [self.episode(c) for c in list(MODULE.CHANNEL_NAMES)[:3]],
        }
        story_path = MODULE.ROOT / data["episodes"][0]["story_file"]
        story_path.write_text(json.dumps(["not", "a", "story", "object"]), encoding="utf-8")
        errors = MODULE.validate_manifest(data)
        self.assertTrue(any("storyboard must be a JSON object with a non-empty episode_id" in error for error in errors))

    def test_duplicate_artwork_shot_id_is_blocked(self):
        data = {
            "delivery_status": "ready",
            "production_date": "2026-12-20",
            "episodes": [self.episode(c) for c in list(MODULE.CHANNEL_NAMES)[:3]],
        }
        review_path = MODULE.ROOT / data["episodes"][0]["artwork_review_file"]
        review_data = json.loads(review_path.read_text(encoding="utf-8"))
        review_data["reviews"][9]["shot_id"] = "01"
        review_path.write_text(json.dumps(review_data), encoding="utf-8")
        errors = MODULE.validate_manifest(data)
        self.assertTrue(any("exactly once" in error for error in errors))

    def test_non_object_artwork_review_is_blocked(self):
        data = {
            "delivery_status": "ready",
            "production_date": "2026-12-20",
            "episodes": [self.episode(c) for c in list(MODULE.CHANNEL_NAMES)[:3]],
        }
        review_path = MODULE.ROOT / data["episodes"][0]["artwork_review_file"]
        review_data = json.loads(review_path.read_text(encoding="utf-8"))
        review_data["reviews"][0] = None
        review_path.write_text(json.dumps(review_data), encoding="utf-8")
        errors = MODULE.validate_manifest(data)
        self.assertTrue(any("must be an object" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
