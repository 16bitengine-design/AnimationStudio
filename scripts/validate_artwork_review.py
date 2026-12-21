#!/usr/bin/env python3
"""Validate a per-image four-pass artwork review record before integration."""
from __future__ import annotations
import argparse, hashlib, json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

PASS_IDS = ["brief_compliance", "technical_and_visual_quality", "continuity_and_episode_fit", "post_repair_final_confirmation"]
PASS_CHECKS = {
    "brief_compliance": ["storyboard_action_visible", "all_named_objects_present", "shot_purpose_and_framing_match", "no_unrequested_story_elements"],
    "technical_and_visual_quality": ["1080x1920_rgb_jpeg_verified", "100_percent_detail_and_edges_checked", "phone_size_readability_checked", "lighting_color_and_physical_coherence_checked", "no_generation_artifacts_or_text"],
    "continuity_and_episode_fit": ["episode_anchor_match_checked", "adjacent_shot_continuity_checked", "character_prop_environment_consistency_checked", "channel_visual_identity_checked"],
    "post_repair_final_confirmation": ["final_file_reopened_and_rechecked", "all_prior_defects_resolved", "final_scores_confirmed", "final_hash_matches_all_reviews"],
}
SCORES = ["story_action_clarity", "object_accuracy", "detail_and_edge_quality", "lighting_and_color", "composition_and_phone_readability", "anatomy_and_physical_coherence", "continuity"]

def validate(record: dict, root: Path) -> list[str]:
    if not isinstance(record, dict):
        return ["review record must be an object"]
    errors=[]
    for field in ("channel","episode_id","shot_id","file","sha256","passes","rights_review","final_status"):
        if field not in record: errors.append(f"missing required field: {field}")
    if errors: return errors
    for identity_field in ("channel", "episode_id", "shot_id"):
        if not isinstance(record[identity_field], str) or not record[identity_field].strip():
            errors.append(f"{identity_field} must be a non-empty string")
    if errors: return errors
    if not isinstance(record["file"], str) or not record["file"].strip():
        return ["artwork file path must be a non-empty string"]
    path=(root / record["file"]).resolve()
    if root.resolve() not in path.parents or not path.is_file():
        return [f"artwork file missing or outside root: {record['file']}"]
    file_bytes = path.read_bytes()
    if not file_bytes:
        errors.append("artwork file is empty")
    digest=hashlib.sha256(file_bytes).hexdigest()
    if digest != record["sha256"]: errors.append("current artwork SHA-256 does not match reviewed file")
    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            if image.format != "JPEG":
                errors.append("artwork must be a genuine JPEG file")
            if image.size != (1080, 1920):
                errors.append(f"artwork dimensions must be exactly 1080x1920, found {image.width}x{image.height}")
            if image.mode != "RGB":
                errors.append(f"artwork colour mode must be RGB, found {image.mode}")
    except Exception as exc:
        errors.append(f"artwork image cannot be decoded and verified: {exc}")
    passes=record["passes"]
    if not isinstance(passes,list) or len(passes)!=4:
        errors.append("exactly four documented review passes are required")
        passes=[]
    seen=[]
    for item in passes:
        if not isinstance(item, dict):
            errors.append("review pass entry must be an object")
            seen.append(None)
            continue
        pid=item.get("pass_id")
        seen.append(pid)
        if pid not in PASS_IDS: errors.append(f"unknown review pass: {pid}")
        if not isinstance(item.get("reviewer"), str) or not item["reviewer"].strip():
            errors.append(f"{pid}: reviewer and UTC timestamp required")
        timestamp = item.get("reviewed_at_utc")
        try:
            parsed = datetime.fromisoformat(str(timestamp).replace("Z", "+00:00"))
            if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
                raise ValueError("timestamp must be UTC and timezone-aware")
        except (TypeError, ValueError):
            errors.append(f"{pid}: reviewed_at_utc must be a valid timezone-aware UTC timestamp")
        if item.get("file_sha256") != digest: errors.append(f"{pid}: review hash does not match current artwork")
        checks=item.get("checks")
        if not isinstance(checks,dict) or set(checks) != set(PASS_CHECKS.get(pid, [])) or any(v != "pass" for v in checks.values()):
            errors.append(f"{pid}: all required checklist items must be present and marked pass")
        scores=item.get("scores")
        if not isinstance(scores,dict) or any(type(scores.get(k)) is not int or scores[k] < 4 or scores[k] > 5 for k in SCORES):
            errors.append(f"{pid}: all seven quality scores must be integers from 4 to 5")
        if item.get("critical_defects") != []: errors.append(f"{pid}: critical defects must be empty")
        if not item.get("findings"): errors.append(f"{pid}: findings/inspection notes are required")
    if seen != PASS_IDS: errors.append("review passes must appear exactly once and in required order")
    rights=record["rights_review"]
    if not isinstance(rights,dict) or rights.get("reviewed") is not True or rights.get("commercial_use_approved") is not True or not rights.get("licence_evidence"):
        errors.append("separate documented commercial-use rights approval is required")
    if record["final_status"] != "approved": errors.append("final_status must be approved")
    return errors

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("review_record",type=Path)
    parser.add_argument("--root",type=Path,default=Path("."))
    args=parser.parse_args()
    records=json.loads(args.review_record.read_text(encoding="utf-8"))
    if isinstance(records,dict): records=records.get("reviews",[])
    if not isinstance(records,list) or not records: raise SystemExit("review record must contain a non-empty reviews array")
    errors=[]
    for i,record in enumerate(records):
        errors.extend(f"review {i+1}: {e}" for e in validate(record,args.root))
    if errors: raise SystemExit("\n".join(errors))
    print(f"Validated {len(records)} artwork review records: four passes, current hashes and rights approvals.")

if __name__=="__main__": main()
