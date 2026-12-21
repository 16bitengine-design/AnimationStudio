#!/usr/bin/env python3
"""Fail-closed preproduction entertainment review validator."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DIMENSIONS = (
    "opening_hook", "protagonist_goal", "conflict_and_stakes", "escalation",
    "visual_readability_without_dialogue", "character_or_subject_expression",
    "surprise_or_emotional_turn", "payoff", "rewatch_or_share_value",
    "thumbnail_curiosity",
)


def validate_review(story: dict, review: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(story, dict) or not isinstance(review, dict):
        return ["Story and entertainment review must both be JSON objects."]
    if story.get("episode_id") != review.get("episode_id"):
        errors.append("Review episode_id must match the story.")
    if review.get("decision") != "approved":
        errors.append("Entertainment review decision must be approved.")
    if not isinstance(review.get("reviewer"), str) or not review["reviewer"].strip():
        errors.append("A named human reviewer is required.")
    if not isinstance(review.get("reviewed_at_utc"), str) or not review["reviewed_at_utc"].endswith("Z"):
        errors.append("reviewed_at_utc must be an explicit UTC timestamp ending in Z.")
    scores = review.get("scores")
    if not isinstance(scores, dict):
        errors.append("scores must contain all ten entertainment dimensions.")
        scores = {}
    for dimension in DIMENSIONS:
        value = scores.get(dimension)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 1 <= value <= 5:
            errors.append(f"Missing or invalid 1–5 score: {dimension}.")
        elif value < 4:
            errors.append(f"Entertainment score below 4/5: {dimension} ({value}).")
    for field in ("hook_evidence", "protagonist_and_goal", "conflict_and_stakes",
                  "escalation_evidence", "payoff_evidence", "thumbnail_concept",
                  "hard_rejection_check"):
        value = review.get(field)
        if not isinstance(value, str) or len(value.strip()) < 20:
            errors.append(f"{field} must contain at least 20 characters of specific evidence.")
    if review.get("hard_rejection_check") and review.get("hard_rejections_found") is not False:
        errors.append("hard_rejections_found must be false for approval.")
    if review.get("hard_rejections_found") is not False:
        errors.append("Any unresolved hard rejection blocks production.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story_file", type=Path)
    parser.add_argument("review_file", type=Path)
    args = parser.parse_args()
    try:
        story = json.loads(args.story_file.read_text(encoding="utf-8"))
        review = json.loads(args.review_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ENTERTAINMENT GATE ERROR: {exc}", file=sys.stderr)
        return 2
    errors = validate_review(story, review)
    if errors:
        print("Entertainment gate rejected:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Entertainment gate passed: {story['episode_id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
