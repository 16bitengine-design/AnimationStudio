#!/usr/bin/env python3
"""Create a fresh full-history originality comparison report for one candidate episode."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
try:
    from scripts.compare_episode_history import compare, load_history
except ModuleNotFoundError:  # Direct execution: python scripts/create_episode_originality_report.py
    from compare_episode_history import compare, load_history

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--history-root", type=Path, default=Path("episodes"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        candidate = json.loads(args.candidate.read_text(encoding="utf-8"))
        if not isinstance(candidate, dict):
            raise ValueError("candidate story must be a JSON object")
        report = compare({**candidate, "_source_path": str(args.candidate.resolve())},
                         load_history(args.history_root))
        if report["history_count_compared"] < 1:
            raise ValueError("no prior episode or pilot history is available; refusing to claim originality")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ORIGINALITY REPORT BLOCKED: {exc}", file=sys.stderr)
        return 2
    print(f"Created full-history comparison report: {args.output}")
    print(f"Compared {report['history_count_compared']} prior concepts/videos "
          f"({report['same_channel_comparisons']} same-channel, {report['cross_channel_comparisons']} cross-channel).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
