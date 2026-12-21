#!/usr/bin/env python3
"""Create a human-review scaffold from a freshly generated episode originality report."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCORE_DIMENSIONS = (
    "premise_originality",
    "story_authenticity_and_internal_logic",
    "viewer_hook_and_curiosity",
    "emotional_or_intellectual_engagement",
    "visual_distinctiveness",
    "pacing_and_clarity",
    "character_motivation_and_believable_consequences",
    "ending_and_payoff",
    "difference_from_recent_channel_output",
    "difference_from_other_channels",
)


def build_template(report: dict) -> dict:
    comparisons = report.get("comparisons")
    if not isinstance(comparisons, list):
        raise ValueError("comparison report must contain a comparisons list")
    ids = [item.get("episode_id") for item in comparisons if isinstance(item, dict)]
    if len(ids) != len(comparisons) or any(not isinstance(item, str) or not item for item in ids):
        raise ValueError("every comparison must contain a non-empty episode_id")
    return {
        "candidate_episode_id": report.get("candidate_episode_id"),
        "candidate_channel_id": report.get("candidate_channel_id"),
        "closest_prior_episode_comparisons": ids,
        "closest_same_channel_video_comparisons": [
            item["episode_id"] for item in comparisons if item.get("same_channel") is True
        ],
        "closest_cross_channel_video_comparisons": [
            item["episode_id"] for item in comparisons if item.get("same_channel") is False
        ],
        "pairwise_similarity_findings": [
            {
                "episode_id": item["episode_id"],
                "human_assessment": "",
                "substantive_difference": "",
                "viewer_experience_difference": "",
                "decision": "pending",
            }
            for item in comparisons
        ],
        "premise_and_structure_difference": "",
        "distinctive_viewer_experience": "",
        "authenticity_and_internal_logic_notes": "",
        "creative_review_scores": {dimension: None for dimension in SCORE_DIMENSIONS},
        "reviewer": "",
        "reviewed_at_utc": "",
        "decision": "pending",
        "repair_notes": "",
        "full_history_comparison_completed": False,
        "_instructions": (
            "Human reviewer: inspect every pairwise comparison, including same-channel episodes. "
            "Write substantive differences and viewer-experience distinctions for every pair. Set each "
            "pairwise decision to distinct only when the differences are genuine; unresolved or similar "
            "pairs must block overall approval. Fill all ten scores with 1-5 values; every score must be "
            "at least 4 for approval. Record reviewer and UTC timestamp. Set full_history_comparison_completed "
            "true only after checking every comparison. Set overall decision to approved only after all "
            "critical checks pass. This scaffold is not approval."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("comparison_report", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = json.loads(args.comparison_report.read_text(encoding="utf-8"))
        if not isinstance(report, dict):
            raise ValueError("comparison report must be a JSON object")
        if report.get("history_count_compared", 0) < 1:
            raise ValueError("cannot prepare review without prior episode history")
        template = build_template(report)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(template, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ORIGINALITY REVIEW TEMPLATE BLOCKED: {exc}", file=sys.stderr)
        return 2
    print(f"Created human-review scaffold: {args.output}")
    print(f"Included {len(template['pairwise_similarity_findings'])} prior episodes. Human review is still required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
