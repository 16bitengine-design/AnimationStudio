#!/usr/bin/env python3
"""Ensure every inspection-pilot shot has a unique, complete artwork brief."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / "production" / "inspection-pilot-storyboards.json"
BRIEFS = ROOT / "production" / "inspection-pilot-artwork-briefs.json"


def validate(story, briefs):
    expected = {
        (pilot["channel"], shot[0])
        for pilot in story.get("pilots", [])
        for shot in pilot.get("shots", [])
    }
    actual = [(item.get("channel"), item.get("shot_id")) for item in briefs.get("shots", [])]
    errors = []
    if len(actual) != len(set(actual)):
        errors.append("artwork briefs contain duplicate channel/shot identifiers")
    if set(actual) != expected:
        errors.append("artwork briefs must cover exactly every storyboard shot")
    if len(actual) != 50:
        errors.append("the five pilots must have exactly 50 shot briefs")
    for item in briefs.get("shots", []):
        key = f'{item.get("channel")}/{item.get("shot_id")}'
        if item.get("status") != "brief_ready_artwork_not_created":
            errors.append(f"{key}: artwork status must not imply artwork exists")
        if not item.get("artwork_direction") or not item.get("continuity_requirement"):
            errors.append(f"{key}: detailed artwork direction and continuity requirement are required")
        if item.get("minimum_dimensions") != {"width": 1080, "height": 1920}:
            errors.append(f"{key}: minimum artwork dimensions must be 1080x1920")
    return errors


def main():
    story = json.loads(STORY.read_text(encoding="utf-8"))
    briefs = json.loads(BRIEFS.read_text(encoding="utf-8"))
    errors = validate(story, briefs)
    if errors:
        raise SystemExit("\\n".join(errors))
    print("Validated 50 unique shot-specific artwork briefs; no artwork is falsely marked created.")


if __name__ == "__main__":
    main()
