#!/usr/bin/env python3
"""Compare a candidate story with every archived episode; lexical signals require human review."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

WORD_RE = re.compile(r"[a-z0-9]+")


def tokens(value: Any) -> set[str]:
    if isinstance(value, str):
        return set(WORD_RE.findall(value.lower()))
    if isinstance(value, list):
        result: set[str] = set()
        for item in value:
            result |= tokens(item)
        return result
    if isinstance(value, dict):
        result: set[str] = set()
        for item in value.values():
            result |= tokens(item)
        return result
    return set()


def similarity(left: Any, right: Any) -> float:
    a, b = tokens(left), tokens(right)
    if not a or not b:
        return 0.0
    return round(len(a & b) / len(a | b), 4)


def dimensions(story: dict) -> dict[str, Any]:
    return {
        "premise": story.get("logline", ""),
        "beats": story.get("beats", []),
        "shot_language": [
            {"visual_action": s.get("visual_action", ""), "camera": s.get("camera", ""),
             "transition": s.get("transition", "")}
            for s in story.get("shots", []) if isinstance(s, dict)
        ],
        "causal_mechanism": story.get("causal_chains", []),
        "visual_identity": story.get("visual_bible", {}),
    }


def load_history(history_root: Path) -> list[dict]:
    """Load archived episode stories plus the five pre-production pilot concepts."""
    history = []
    for path in sorted(history_root.rglob("story.json")):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
            record["_source_path"] = str(path.resolve())
            history.append(record)
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Cannot read history story {path}: {exc}") from exc

    pilot_path = history_root.parent / "production" / "inspection-pilot-storyboards.json"
    if pilot_path.is_file():
        try:
            pilot_data = json.loads(pilot_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Cannot read pilot history {pilot_path}: {exc}") from exc
        for pilot in pilot_data.get("pilots", []):
            channel = pilot.get("channel", "unknown")
            shots = pilot.get("shots", [])
            history.append({
                "_source_path": f"{pilot_path.resolve()}#{channel}",
                "episode_id": f"inspection-pilot-{channel}",
                "channel_id": channel,
                "logline": f'{pilot.get("title", "")}. {pilot.get("story_logic", "")}',
                "beats": [{"visual_action": shot[2], "audience_understands": shot[3]}
                          for shot in shots if isinstance(shot, list) and len(shot) >= 4],
                "shots": [{"visual_action": shot[2], "camera": "", "transition": ""}
                          for shot in shots if isinstance(shot, list) and len(shot) >= 4],
                "causal_chains": [{"cause": pilot.get("story_logic", "")}],
                "visual_bible": {"art_direction": pilot.get("visual_identity", "")},
            })
    return history


def compare(candidate: dict, history: list[dict], threshold: float = 0.62) -> dict:
    candidate_dimensions = dimensions(candidate)
    comparisons = []
    for previous in history:
        if candidate.get("_source_path") and previous.get("_source_path") == candidate.get("_source_path"):
            continue
        previous_dimensions = dimensions(previous)
        scores = {
            key: similarity(candidate_dimensions[key], previous_dimensions[key])
            for key in candidate_dimensions
        }
        highest = max(scores.values(), default=0.0)
        comparisons.append({
            "episode_id": previous.get("episode_id", "unknown"),
            "channel_id": previous.get("channel_id", "unknown"),
            "same_channel": previous.get("channel_id") == candidate.get("channel_id"),
            "dimension_similarity": scores,
            "highest_lexical_similarity": highest,
            "human_review_required": highest >= threshold,
            "interpretation": "lexical warning only; low overlap does not prove semantic originality",
        })
    comparisons.sort(key=lambda item: (not item["same_channel"], -item["highest_lexical_similarity"], item["episode_id"]))
    return {
        "candidate_episode_id": candidate.get("episode_id"),
        "candidate_channel_id": candidate.get("channel_id"),
        "history_count_compared": len(comparisons),
        "same_channel_comparisons": sum(item["same_channel"] for item in comparisons),
        "cross_channel_comparisons": sum(not item["same_channel"] for item in comparisons),
        "threshold": threshold,
        "comparisons": comparisons,
        "automated_decision": "human_review_required" if any(x["human_review_required"] for x in comparisons) else "no_high_lexical_overlap_detected",
        "limitation": "This report detects lexical overlap only. Human review must still compare meaning, story structure, authenticity, visual expression, and viewer experience.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path, help="Candidate episode story JSON")
    parser.add_argument("--history-root", type=Path, default=Path("episodes"))
    parser.add_argument("--threshold", type=float, default=0.62)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 0 < args.threshold <= 1:
        parser.error("--threshold must be greater than 0 and at most 1")
    try:
        candidate = json.loads(args.candidate.read_text(encoding="utf-8"))
        candidate["_source_path"] = str(args.candidate.resolve())
        history = load_history(args.history_root)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"EPISODE COMPARISON ERROR: {exc}", file=sys.stderr)
        return 2
    report = compare(candidate, history, args.threshold)
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
