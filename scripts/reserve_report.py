#!/usr/bin/env python3
"""Report production-ready topic reserves for all five independent channels."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANNELS = (
    "consequence-engine",
    "feelings-have-physics",
    "civilizations-of-the-impossible",
    "living-blueprint",
    "the-unseen-connection",
)
DEFAULT_TARGET = 10
MINIMUM_SCORE = 75


QUALITY_WEIGHTS = {
    "originality": 25,
    "clarity": 20,
    "emotional_impact": 15,
    "visual_potential": 20,
    "pacing": 10,
    "payoff": 10,
}


def calculate_quality_score(quality: object) -> int:
    if not isinstance(quality, dict) or set(quality) != set(QUALITY_WEIGHTS):
        raise ValueError("quality must contain exactly the six defined rating dimensions")
    for key, value in quality.items():
        if type(value) is not int or not 1 <= value <= 5:
            raise ValueError(f"{key} must be an integer from 1 to 5")
    return round(sum((quality[key] / 5) * weight for key, weight in QUALITY_WEIGHTS.items()))


def is_production_ready(topic: dict) -> tuple[bool, list[str]]:
    reasons = []
    try:
        calculated_score = calculate_quality_score(topic.get("quality"))
    except ValueError as exc:
        calculated_score = None
        reasons.append(str(exc))

    saved_score = topic.get("quality_score")
    if calculated_score is not None:
        if calculated_score < MINIMUM_SCORE:
            reasons.append(f"calculated quality score must be >= {MINIMUM_SCORE}")
        if type(saved_score) is not int or saved_score != calculated_score:
            reasons.append("saved quality_score is missing or does not match the calculated score")

    check = topic.get("duplicate_check")
    if not isinstance(check, dict):
        reasons.append("duplicate_check record is missing")
    else:
        if check.get("checked") is not True:
            reasons.append("duplicate check has not been completed")
        if check.get("scope") != "all_five_channels":
            reasons.append("duplicate check does not cover all five channels")
        if check.get("result") != "clear":
            reasons.append("duplicate check is not clear")
    return not reasons, reasons


def build_report(root: Path) -> dict:
    channels = []
    for channel_id in CHANNELS:
        path = root / "topics" / f"{channel_id}.json"
        if not path.is_file():
            channels.append({
                "channel_id": channel_id,
                "error": "topic library missing",
                "production_ready_count": 0,
                "reserve_target": DEFAULT_TARGET,
                "shortfall": DEFAULT_TARGET,
                "needs_replenishment": True,
            })
            continue
        try:
            library = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            channels.append({
                "channel_id": channel_id,
                "error": f"cannot read library: {exc}",
                "production_ready_count": 0,
                "reserve_target": DEFAULT_TARGET,
                "shortfall": DEFAULT_TARGET,
                "needs_replenishment": True,
            })
            continue

        target = library.get("reserve_target", DEFAULT_TARGET)
        if type(target) is not int or target < 1:
            target = DEFAULT_TARGET
        ready = []
        blocked = []
        for topic in library.get("topics", []):
            if not isinstance(topic, dict):
                continue
            if topic.get("status") == "production_ready":
                valid, reasons = is_production_ready(topic)
                if valid:
                    ready.append(topic.get("id", "unknown"))
                else:
                    blocked.append({"topic_id": topic.get("id", "unknown"), "reasons": reasons})
        count = len(ready)
        channels.append({
            "channel_id": channel_id,
            "production_ready_count": count,
            "reserve_target": target,
            "shortfall": max(0, target - count),
            "needs_replenishment": count < target,
            "ready_topic_ids": ready,
            "invalid_ready_entries": blocked,
        })
    return {
        "minimum_quality_score": MINIMUM_SCORE,
        "channel_count": len(channels),
        "total_production_ready": sum(c["production_ready_count"] for c in channels),
        "channels_needing_replenishment": sum(bool(c["needs_replenishment"]) for c in channels),
        "channels": channels,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root (defaults to this project)")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any channel is below its reserve target or has invalid ready entries")
    args = parser.parse_args()
    report = build_report(args.root)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if args.strict and any(
        channel.get("needs_replenishment") or channel.get("invalid_ready_entries") or channel.get("error")
        for channel in report["channels"]
    ):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
