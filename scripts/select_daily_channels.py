#!/usr/bin/env python3
"""Choose three distinct channels per production day using a deterministic five-day rotation."""
from __future__ import annotations
import argparse
import json
from datetime import date

CHANNELS = [
    "consequence-engine",
    "feelings-have-physics",
    "civilizations-of-the-impossible",
    "living-blueprint",
    "the-unseen-connection",
]
ANCHOR_MONDAY = date(2026, 12, 21)


def channels_for_day(day: date) -> list[str]:
    day_offset = (day - ANCHOR_MONDAY).days % len(CHANNELS)
    start_offset = (0, 3, 1, 4, 2)[day_offset]
    return [CHANNELS[(start_offset + index) % len(CHANNELS)] for index in range(3)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", required=True, help="Production date in Uganda local calendar (YYYY-MM-DD)")
    args = parser.parse_args()
    try:
        day = date.fromisoformat(args.date)
    except ValueError as exc:
        parser.error(f"invalid production date: {exc}")
    print(json.dumps({
        "production_date": day.isoformat(),
        "timezone": "Africa/Kampala",
        "daily_video_target": 3,
        "sequence": channels_for_day(day),
        "sequence_is_sequential": True,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
