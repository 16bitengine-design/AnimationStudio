#!/usr/bin/env python3
"""Reserve the highest-scoring unused production-ready topic per channel.

This creates selection records only. It does not generate stories, assets, videos,
metadata, or publish anything.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUALITY_WEIGHTS = {
    "originality": 25,
    "clarity": 20,
    "emotional_impact": 15,
    "visual_potential": 20,
    "pacing": 10,
    "payoff": 10,
}
MINIMUM_SCORE = 75
LEDGER_PATH = Path("episodes/selection-ledger.json")


def quality_score(topic: dict) -> int | None:
    quality = topic.get("quality")
    if not isinstance(quality, dict) or set(quality) != set(QUALITY_WEIGHTS):
        return None
    if any(type(quality[k]) is not int or not 1 <= quality[k] <= 5 for k in QUALITY_WEIGHTS):
        return None
    return round(sum(quality[k] / 5 * weight for k, weight in QUALITY_WEIGHTS.items()))


def eligible(topic: dict) -> bool:
    score = quality_score(topic)
    check = topic.get("duplicate_check")
    return (
        topic.get("status") == "production_ready"
        and score is not None
        and score >= MINIMUM_SCORE
        and topic.get("quality_score") == score
        and isinstance(check, dict)
        and check.get("checked") is True
        and check.get("scope") == "all_five_channels"
        and check.get("result") == "clear"
        and isinstance(topic.get("id"), str)
        and re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", topic["id"]) is not None
    )


def load_ledger(path: Path) -> dict:
    if not path.exists():
        return {"schema_version": 1, "reservations": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema_version") != 1 or not isinstance(data.get("reservations"), list):
        raise ValueError(f"Invalid selection ledger: {path}")
    seen = set()
    for item in data["reservations"]:
        if not isinstance(item, dict) or not isinstance(item.get("channel_id"), str) or not isinstance(item.get("topic_id"), str):
            raise ValueError(f"Malformed reservation in {path}")
        key = (item["channel_id"], item["topic_id"])
        if key in seen:
            raise ValueError(f"Duplicate reservation in {path}: {key}")
        seen.add(key)
    return data


def atomic_write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def select_topics(root: Path, channel_id: str | None = None, now: datetime | None = None, dry_run: bool = False) -> dict:
    config = json.loads((root / "studio/channels.json").read_text(encoding="utf-8"))
    channels = config.get("channels")
    if not isinstance(channels, list) or not channels:
        raise ValueError("studio/channels.json contains no channels")
    chosen_channels = [c for c in channels if channel_id is None or c.get("id") == channel_id]
    if channel_id and not chosen_channels:
        raise ValueError(f"Unknown channel: {channel_id}")

    ledger_path = root / LEDGER_PATH
    ledger = load_ledger(ledger_path)
    used = {(r["channel_id"], r["topic_id"]) for r in ledger["reservations"]}
    timestamp = (now or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    added = []

    for channel in chosen_channels:
        cid = channel["id"]
        library_path = root / channel["library"]
        library = json.loads(library_path.read_text(encoding="utf-8"))
        if library.get("channel_id") != cid or not isinstance(library.get("topics"), list):
            raise ValueError(f"Library/channel mismatch or malformed topics: {library_path}")
        candidates = [
            t for t in library["topics"]
            if isinstance(t, dict) and (cid, t.get("id")) not in used and eligible(t)
        ]
        candidates.sort(key=lambda t: (-quality_score(t), t["id"]))
        if not candidates:
            added.append({"channel_id": cid, "status": "no_eligible_unused_topic"})
            continue
        topic = candidates[0]
        record = {
            "episode_id": f"{cid}-{topic['id']}",
            "channel_id": cid,
            "topic_id": topic["id"],
            "quality_score": quality_score(topic),
            "state": "reserved",
            "reserved_at": timestamp,
            "note": "Topic reserved only; story, storyboard, assets, video, and metadata have not been generated."
        }
        ledger["reservations"].append(record)
        used.add((cid, topic["id"]))
        added.append(record)

    if not dry_run and any(r.get("state") == "reserved" for r in added):
        atomic_write(ledger_path, ledger)
    return {"dry_run": dry_run, "ledger_path": str(LEDGER_PATH), "results": added,
            "new_reservations": sum(r.get("state") == "reserved" for r in added)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--channel", help="Optional channel ID; otherwise process all five")
    parser.add_argument("--dry-run", action="store_true", help="Preview selections without writing the ledger")
    args = parser.parse_args()
    try:
        result = select_topics(args.root, args.channel, dry_run=args.dry_run)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(f"TOPIC SELECTION ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
