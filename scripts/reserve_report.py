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


def is_production_ready(topic: dict) -> tuple[bool, list[str]]:
    reasons = []
    score = topic.get("quality_score")
    if type(score) is not int or score < MINIMUM_SCORE:
        reasons.append(f"quality_score must be an integer >= {MINIMUM_SCORE}")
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
