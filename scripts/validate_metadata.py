#!/usr/bin/env python3
"""Validate title, description, and hashtag overlap for an episode manifest."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from",
    "in", "into", "is", "it", "of", "on", "or", "our", "the", "this", "to",
    "was", "were", "with", "you", "your", "shorts", "video", "watch"
}
WORD_RE = re.compile(r"[a-z0-9]+")


def words(value: str) -> set[str]:
    return {w for w in WORD_RE.findall(value.lower()) if w not in STOP_WORDS and len(w) > 2}


def validate(title: str, description: str, hashtags: list[str]) -> tuple[bool, set[str]]:
    title_words = words(title)
    description_words = words(description)
    hashtag_words = words(" ".join(hashtags))
    shared = title_words & description_words & hashtag_words
    return len(shared) >= 3, shared


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/validate_metadata.py path/to/episode.json")
        return 2
    path = Path(sys.argv[1])
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        metadata = data["metadata"]
        title = metadata["title"]
        description = metadata["description"]
        hashtags = metadata["hashtags"]
        if not isinstance(title, str) or not isinstance(description, str) or not isinstance(hashtags, list):
            raise ValueError("title/description must be strings and hashtags must be an array")
        passed, shared = validate(title, description, hashtags)
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(f"METADATA VALIDATION ERROR: {exc}")
        return 2

    result = "PASS" if passed else "FAIL"
    print(f"METADATA OVERLAP {result}: {len(shared)} meaningful shared words")
    print("Shared words: " + ", ".join(sorted(shared)))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
