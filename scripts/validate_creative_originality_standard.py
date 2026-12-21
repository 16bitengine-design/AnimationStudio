#!/usr/bin/env python3
"""Validate the mandatory creative originality policy contract."""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "production" / "creative-originality-standard.json"

REQUIRED_PROHIBITIONS = {
    "templated_content", "inauthentic_content", "reused_content",
    "superficial_variation", "repetitive_content", "competitor_imitation",
}
REQUIRED_REVIEW_FIELDS = {
    "closest_prior_episode_comparisons", "premise_and_structure_difference",
    "distinctive_viewer_experience", "authenticity_and_internal_logic_notes",
    "creative_review_scores", "reviewer", "reviewed_at_utc", "decision",
    "repair_notes", "closest_same_channel_video_comparisons",
    "closest_cross_channel_video_comparisons", "pairwise_similarity_findings",
    "full_history_comparison_completed",
}
REQUIRED_VIEWER_EXPERIENCE = {
    "Open with an intriguing image, action, question, anomaly, or emotional situation that belongs naturally to this story.",
    "Make every beat earn its screen time by advancing action, emotion, character, world understanding, suspense, or payoff.",
    "Maintain visual legibility and emotional clarity on a phone-sized screen.",
    "Create curiosity without misleading the viewer or withholding basic coherence.",
    "Vary tempo organically: allow quiet, anticipation, acceleration, surprise, and resolution when the story needs them.",
    "Make the ending emotionally or intellectually satisfying; avoid formulaic twists added only to manufacture surprise.",
    "Ensure the story remains understandable without dialogue or narration when that is the channel format.",
}

def validate(data: dict) -> list[str]:
    errors = []
    if data.get("status") != "mandatory_editorial_and_creative_quality_policy":
        errors.append("policy status must remain mandatory")
    missing = REQUIRED_PROHIBITIONS - set(data.get("prohibited", {}))
    if missing:
        errors.append(f"missing prohibited-content rules: {sorted(missing)}")
    if not data.get("originality_checks"):
        errors.append("originality comparison checks are required")
    pairwise = data.get("video_to_video_comparison", {})
    if not pairwise.get("scope") or not pairwise.get("mandatory_pairwise_rule"):
        errors.append("mandatory same-channel and cross-channel video-to-video comparison is required")
    if not pairwise.get("compare_dimensions") or len(pairwise["compare_dimensions"]) < 6:
        errors.append("video-to-video comparison must cover multiple creative dimensions")
    if not pairwise.get("history_requirement"):
        errors.append("full available episode-history comparison is required")
    missing_viewer = REQUIRED_VIEWER_EXPERIENCE - set(data.get("viewer_experience", []))
    if missing_viewer:
        errors.append(f"missing viewer-experience rules: {sorted(missing_viewer)}")
    if data.get("creative_review", {}).get("minimum_score_each") != 4:
        errors.append("every creative review dimension must require at least 4/5")
    if data.get("creative_review", {}).get("review_mode") is None:
        errors.append("human creative review must be explicitly required")
    missing_fields = REQUIRED_REVIEW_FIELDS - set(data.get("episode_review_record", {}).get("required_fields", []))
    if missing_fields:
        errors.append(f"missing episode review fields: {sorted(missing_fields)}")
    if data.get("production_policy", {}).get("quality_over_quantity") is not True:
        errors.append("quality-over-quantity must remain enabled")
    if data.get("production_policy", {}).get("no_fixed_story_beat_sequence") is not True:
        errors.append("a universal story beat sequence must not be imposed")
    return errors

def main() -> int:
    try:
        data = json.loads(POLICY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"CREATIVE POLICY INVALID: {exc}", file=sys.stderr)
        return 1
    errors = validate(data)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Creative originality and viewer-experience policy contract: valid.")
    print("Note: this validates the policy, not the originality of individual episodes.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
