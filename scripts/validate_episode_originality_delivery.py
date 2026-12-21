#!/usr/bin/env python3
"""Fail-closed episode-level originality gate for final delivery."""
from __future__ import annotations
import json
from pathlib import Path
from scripts.compare_episode_history import load_history, compare

REQUIRED_SCORES = {
    "premise_originality", "story_authenticity_and_internal_logic", "viewer_hook_and_curiosity",
    "emotional_or_intellectual_engagement", "visual_distinctiveness", "pacing_and_clarity",
    "character_motivation_and_believable_consequences", "ending_and_payoff",
    "difference_from_recent_channel_output", "difference_from_other_channels",
}
REQUIRED_FIELDS = {
    "closest_prior_episode_comparisons", "premise_and_structure_difference",
    "distinctive_viewer_experience", "authenticity_and_internal_logic_notes",
    "creative_review_scores", "reviewer", "reviewed_at_utc", "decision", "repair_notes",
    "closest_same_channel_video_comparisons", "closest_cross_channel_video_comparisons",
    "pairwise_similarity_findings", "full_history_comparison_completed",
}

def validate(story_path: Path, report_path: Path, review_path: Path, history_root: Path) -> list[str]:
    errors = []
    try:
        story = json.loads(story_path.read_text(encoding="utf-8"))
        report = json.loads(report_path.read_text(encoding="utf-8"))
        review = json.loads(review_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"originality evidence is missing or invalid: {exc}"]
    if not isinstance(story, dict) or not isinstance(report, dict) or not isinstance(review, dict):
        return ["originality evidence files must each contain a JSON object."]
    try:
        history = load_history(history_root)
        expected = compare({**story, "_source_path": str(story_path.resolve())}, history)
    except (OSError, ValueError) as exc:
        return [f"full episode history comparison failed: {exc}"]
    for key in ("candidate_episode_id", "candidate_channel_id", "history_count_compared",
                "same_channel_comparisons", "cross_channel_comparisons"):
        if report.get(key) != expected.get(key):
            errors.append(f"comparison report {key} does not match current complete episode history.")
    if report != expected:
        errors.append("comparison report contents do not exactly match a fresh comparison against the current complete episode history.")
    if not isinstance(report.get("comparisons"), list) or len(report["comparisons"]) != expected["history_count_compared"]:
        errors.append("comparison report does not contain every available prior episode.")
    if report.get("automated_decision") != expected.get("automated_decision"):
        errors.append("comparison report automated decision is stale or inconsistent.")
    if report.get("history_count_compared", 0) < 1:
        errors.append("no prior episode or pilot history was compared.")
    if story.get("episode_id") != report.get("candidate_episode_id") or story.get("channel_id") != report.get("candidate_channel_id"):
        errors.append("comparison report does not identify the delivered episode and channel.")
    missing = REQUIRED_FIELDS - set(review)
    if missing:
        errors.append(f"originality review is missing required fields: {sorted(missing)}")
    if review.get("full_history_comparison_completed") is not True:
        errors.append("human review must confirm full-history video-to-video comparison.")
    if review.get("decision") != "approved":
        errors.append("human originality review decision must be approved.")
    for field in ("reviewer", "reviewed_at_utc", "premise_and_structure_difference",
                  "distinctive_viewer_experience", "authenticity_and_internal_logic_notes"):
        if not isinstance(review.get(field), str) or not review[field].strip():
            errors.append(f"originality review field {field} must be a non-empty string.")
    scores = review.get("creative_review_scores")
    if not isinstance(scores, dict) or set(scores) != REQUIRED_SCORES:
        errors.append("originality review must score all ten required creative dimensions.")
    else:
        for dimension, score in scores.items():
            if not isinstance(score, int) or isinstance(score, bool) or not 4 <= score <= 5:
                errors.append(f"originality score {dimension} must be 4 or 5.")
    comparison_rows = report.get("comparisons", []) if isinstance(report.get("comparisons"), list) else []
    expected_ids = [row.get("episode_id") for row in comparison_rows if isinstance(row, dict)]
    expected_same = [row.get("episode_id") for row in comparison_rows if isinstance(row, dict) and row.get("same_channel") is True]
    expected_cross = [row.get("episode_id") for row in comparison_rows if isinstance(row, dict) and row.get("same_channel") is False]
    for field, expected_ids_for_field in (
        ("closest_prior_episode_comparisons", expected_ids),
        ("closest_same_channel_video_comparisons", expected_same),
        ("closest_cross_channel_video_comparisons", expected_cross),
    ):
        actual = review.get(field)
        if not isinstance(actual, list):
            errors.append(f"originality review field {field} must be a list.")
        elif actual != expected_ids_for_field:
            errors.append(f"originality review field {field} must match every corresponding comparison in the report, in order.")
    findings = review.get("pairwise_similarity_findings")
    if not isinstance(findings, list):
        errors.append("originality review field pairwise_similarity_findings must be a list.")
    elif [item.get("episode_id") for item in findings if isinstance(item, dict)] != expected_ids or len(findings) != len(expected_ids):
        errors.append("pairwise review findings must cover every reported prior episode exactly once and in order.")
    else:
        for item in findings:
            if not isinstance(item, dict):
                errors.append("each pairwise similarity finding must be an object.")
                continue
            for field in ("human_assessment", "substantive_difference", "viewer_experience_difference"):
                if not isinstance(item.get(field), str) or not item[field].strip():
                    errors.append(f"pairwise finding {item.get('episode_id')} requires a non-empty {field}.")
            if item.get("decision") != "distinct":
                errors.append(f"pairwise finding {item.get('episode_id')} must be marked distinct before overall approval.")
    return errors
