#!/usr/bin/env python3
"""Ensure the Claude Code skill body stays identical to the canonical root skill."""
from pathlib import Path
import re
import sys

ROOT = Path("SKILL.md")
CLAUDE = Path(".claude/skills/animationstudio/SKILL.md")


def body(path: Path, frontmatter: bool = False) -> str:
    value = path.read_text(encoding="utf-8")
    if frontmatter:
        match = re.match(r"^---\n[\s\S]*?\n---\n", value)
        if not match:
            raise ValueError(f"{path}: missing YAML frontmatter")
        value = value[match.end():]
    return value.rstrip() + "\n"


def main() -> int:
    try:
        canonical = body(ROOT)
        mirrored = body(CLAUDE, frontmatter=True)
    except (OSError, ValueError) as exc:
        print(f"SKILL SYNC ERROR: {exc}", file=sys.stderr)
        return 2
    if canonical != mirrored:
        print("Skill drift detected: Claude Code skill body differs from root SKILL.md.")
        return 1
    print("Skill sync passed: Claude Code skill matches root SKILL.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
