import hashlib, tempfile, unittest
from pathlib import Path
from PIL import Image
from scripts.validate_artwork_review import PASS_CHECKS, PASS_IDS, SCORES, validate


class ArtworkReviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.art = self.root / "shot.jpg"
        Image.new("RGB", (1080, 1920), (40, 80, 120)).save(self.art, format="JPEG")
        digest = hashlib.sha256(self.art.read_bytes()).hexdigest()
        self.record = {
            "channel": "consequence-engine", "episode_id": "sample-episode-01", "shot_id": "01", "file": "shot.jpg", "sha256": digest,
            "passes": [{
                "pass_id": pid, "reviewer": "reviewer", "reviewed_at_utc": "2026-12-20T10:00:00Z",
                "file_sha256": digest, "checks": {k: "pass" for k in PASS_CHECKS[pid]},
                "scores": {k: 4 for k in SCORES}, "critical_defects": [], "findings": "Inspected and confirmed."
            } for pid in PASS_IDS],
            "rights_review": {"reviewed": True, "commercial_use_approved": True, "licence_evidence": "reviewed licence record"},
            "final_status": "approved"
        }

    def tearDown(self):
        self.tmp.cleanup()

    def test_complete_review_passes(self):
        self.assertEqual(validate(self.record, self.root), [])

    def test_missing_episode_identity_blocks_approval(self):
        del self.record["episode_id"]
        self.assertTrue(any("episode_id" in e for e in validate(self.record, self.root)))

    def test_blank_episode_identity_blocks_approval(self):
        self.record["episode_id"] = "  "
        self.assertTrue(any("episode_id must be a non-empty string" in e for e in validate(self.record, self.root)))

    def test_missing_review_pass_blocks(self):
        self.record["passes"].pop()
        self.assertTrue(any("exactly four" in e for e in validate(self.record, self.root)))

    def test_changed_file_invalidates_review(self):
        Image.new("RGB", (1080, 1920), (90, 20, 30)).save(self.art, format="JPEG")
        self.assertTrue(any("SHA-256" in e for e in validate(self.record, self.root)))

    def test_rights_are_separate_mandatory_gate(self):
        self.record["rights_review"]["commercial_use_approved"] = False
        self.assertTrue(any("rights approval" in e for e in validate(self.record, self.root)))

    def test_incomplete_checklist_blocks(self):
        self.record["passes"][0]["checks"] = {"storyboard_action_visible": "pass"}
        self.assertTrue(any("required checklist" in e for e in validate(self.record, self.root)))

    def test_wrong_dimensions_block_approval(self):
        Image.new("RGB", (720, 1280)).save(self.art, format="JPEG")
        self.assertTrue(any("exactly 1080x1920" in e for e in validate(self.record, self.root)))

    def test_non_rgb_artwork_blocks_approval(self):
        Image.new("L", (1080, 1920)).save(self.art, format="JPEG")
        self.assertTrue(any("colour mode must be RGB" in e for e in validate(self.record, self.root)))

    def test_non_image_bytes_block_approval(self):
        self.art.write_bytes(b"not an image")
        self.assertTrue(any("cannot be decoded" in e for e in validate(self.record, self.root)))

    def test_naive_review_timestamp_blocks_approval(self):
        self.record["passes"][0]["reviewed_at_utc"] = "2026-12-20T10:00:00"
        self.assertTrue(any("timezone-aware UTC" in e for e in validate(self.record, self.root)))

    def test_boolean_quality_score_is_not_accepted_as_integer(self):
        self.record["passes"][0]["scores"][SCORES[0]] = True
        self.assertTrue(any("seven quality scores" in e for e in validate(self.record, self.root)))

    def test_non_object_pass_is_rejected_without_crashing(self):
        self.record["passes"][1] = None
        errors = validate(self.record, self.root)
        self.assertTrue(any("pass entry must be an object" in e for e in errors))

    def test_non_object_review_is_rejected_without_crashing(self):
        self.assertTrue(any("review record must be an object" in e for e in validate(None, self.root)))

    def test_low_score_blocks(self):
        self.record["passes"][0]["scores"][SCORES[0]] = 3
        self.assertTrue(any("seven quality scores" in e for e in validate(self.record, self.root)))


if __name__ == "__main__":
    unittest.main()
