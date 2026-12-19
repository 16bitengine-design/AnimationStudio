#!/usr/bin/env python3
"""Validate AnimationStudio topic libraries using only the Python standard library."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANNELS = {
    "consequence-engine",
    "feelings-have-physics",
    "civilizations-of-the-impossible",
    "living-blueprint",
    "the-unseen-connection",
}
REQUIRED = {"id", "premise", "hook", "synopsis", "visual_payoff", "quality", "status"}
QUALITY_KEYS = {"originality", "clarity", "emotional_impact", "visual_potential", "pacing", "payoff"}
WORD_RE = re.compile(r"[a-z0-9]+")


def normalise(text: str) -> set[str]:
    return set(WORD_RE.findall(text.lower()))


def similarity(a: str, b: str) -> float:
    left, right = normalise(a), normalise(b)
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def main() -> int:
    errors: list[str] = []
    seen_ids: dict[str, str] = {}
    premises: list[tuple[str, str, str]] = []
    found: set[str] = set()

    for channel in sorted(CHANNELS):
        path = ROOT / "topics" / f"{channel}.json"
        if not path.is_file():
            errors.append(f"Missing library: {path.relative_to(ROOT)}")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{path.name}: cannot read valid JSON ({exc})")
            continue

        found.add(channel)
        if data.get("channel_id") != channel:
            errors.append(f"{path.name}: channel_id does not match filename")
        if data.get("duplicate_check_scope") != "all_five_channels":
            errors.append(f"{path.name}: duplicate check must cover all five channels")
        if not isinstance(data.get("topics"), list):
            errors.append(f"{path.name}: topics must be an array")
            continue

        for index, topic in enumerate(data["topics"]):
            label = f"{path.name} topic[{index}]"
            if not isinstance(topic, dict):
                errors.append(f"{label}: expected object")
                continue
            missing = REQUIRED - topic.keys()
            if missing:
                errors.append(f"{label}: missing fields {', '.join(sorted(missing))}")
                continue
            topic_id = topic["id"]
            if topic_id in seen_ids:
                errors.append(f"{label}: duplicate topic ID {topic_id!r} also in {seen_ids[topic_id]}")
            else:
                seen_ids[topic_id] = label
            quality = topic["quality"]
            if not isinstance(quality, dict) or set(quality) != QUALITY_KEYS:
                errors.append(f"{label}: quality must contain exactly {', '.join(sorted(QUALITY_KEYS))}")
            elif any(type(v) is not int or not 1 <= v <= 5 for v in quality.values()):
                errors.append(f"{label}: every quality score must be an integer from 1 to 5")
            if topic.get("status") not in {"candidate", "production_ready", "in_production", "produced", "rejected"}:
                errors.append(f"{label}: invalid status")
            premise = topic.get("premise", "")
            if isinstance(premise, str) and premise.strip():
                premises.append((channel, topic_id, premise))

    # Flag high lexical overlap for human review; this is a heuristic, not semantic proof.
    for i, (channel_a, id_a, premise_a) in enumerate(premises):
        for channel_b, id_b, premise_b in premises[i + 1:]:
            if channel_a != channel_b and similarity(premise_a, premise_b) >= 0.72:
                errors.append(
                    f"Cross-channel premise collision (review required): {channel_a}/{id_a} "
                    f"and {channel_b}/{id_b}"
                )

    if found != CHANNELS:
        errors.append("Not all five channel libraries were validated")
    if errors:
        print("VALIDATION FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    count = sum(len(json.loads((ROOT / "topics" / f"{c}.json").read_text())["topics"]) for c in CHANNELS)
    print(f"VALIDATION PASSED: {len(CHANNELS)} channel libraries; {count} topics.")
    print("Note: lexical collision checks are a lightweight warning, not a semantic originality guarantee.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
