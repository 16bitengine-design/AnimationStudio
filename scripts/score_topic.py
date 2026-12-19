#!/usr/bin/env python3
"""Calculate a weighted 0–100 topic score from six 1–5 ratings."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

WEIGHTS = {
    "originality": 25,
    "clarity": 20,
    "emotional_impact": 15,
    "visual_potential": 20,
    "pacing": 10,
    "payoff": 10,
}
READY_THRESHOLD = 75


def score_topic(quality: dict) -> int:
    if set(quality) != set(WEIGHTS):
        raise ValueError(f"quality must contain exactly: {', '.join(WEIGHTS)}")
    for key, value in quality.items():
        if type(value) is not int or not 1 <= value <= 5:
            raise ValueError(f"{key} must be an integer from 1 to 5")
    return round(sum((quality[key] / 5) * weight for key, weight in WEIGHTS.items()))


def is_production_ready(score: int, duplicate_check: object) -> bool:
    if score < READY_THRESHOLD or not isinstance(duplicate_check, dict):
        return False
    return (
        duplicate_check.get("checked") is True
        and duplicate_check.get("scope") == "all_five_channels"
        and duplicate_check.get("result") == "clear"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path, help="Path to a channel topic-library JSON file")
    args = parser.parse_args()
    try:
        library = json.loads(args.library.read_text(encoding="utf-8"))
        topics = library["topics"]
        for topic in topics:
            result = score_topic(topic["quality"])
            topic["quality_score"] = result
            # A score alone never clears a topic: originality review must also be clear.
            check = topic.get("duplicate_check", {})
            if is_production_ready(result, check):
                topic["status"] = "production_ready"
            elif topic.get("status") == "production_ready":
                topic["status"] = "candidate"
        args.library.write_text(json.dumps(library, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(f"TOPIC SCORING ERROR: {exc}")
        return 2
    print(f"Scored {len(topics)} topics in {args.library}; production-ready threshold: {READY_THRESHOLD}/100.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
