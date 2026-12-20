#!/usr/bin/env python3
"""Validate the five inspection-pilot storyboards and their timing contract."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "production" / "inspection-pilot-storyboards.json"
EXPECTED_CHANNELS = {
    "consequence-engine",
    "feelings-have-physics",
    "civilizations-of-the-impossible",
    "living-blueprint",
    "the-unseen-connection",
}


def validate(data):
    errors = []
    if data.get("global_constraints", {}).get("duration_seconds") != 50:
        errors.append("pilot duration must be exactly 50 seconds")
    if data.get("global_constraints", {}).get("aspect_ratio") != "9:16":
        errors.append("aspect ratio must be 9:16")
    pilots = data.get("pilots", [])
    channels = [p.get("channel") for p in pilots]
    if len(pilots) != 5 or set(channels) != EXPECTED_CHANNELS or len(set(channels)) != 5:
        errors.append("exactly five distinct required channel pilots are required")
    for pilot in pilots:
        channel = pilot.get("channel", "<unknown>")
        shots = pilot.get("shots", [])
        if len(shots) != 10:
            errors.append(f"{channel}: expected exactly 10 shots")
            continue
        for index, shot in enumerate(shots):
            expected_start, expected_end = index * 5, (index + 1) * 5
            if len(shot) != 4:
                errors.append(f"{channel}: shot {index + 1} must have four fields")
                continue
            shot_id, interval, visual, purpose = shot
            if shot_id != f"{index + 1:02d}":
                errors.append(f"{channel}: shot IDs must be sequential")
            if interval != f"{expected_start}-{expected_end}":
                errors.append(f"{channel}: shot {shot_id} has a gap or incorrect interval")
            if not visual.strip() or not purpose.strip():
                errors.append(f"{channel}: shot {shot_id} is missing visual direction or clarity purpose")
        if not pilot.get("visual_identity") or not pilot.get("story_logic"):
            errors.append(f"{channel}: visual identity and story logic are required")
    return errors


def main():
    data = json.loads(PLAN.read_text(encoding="utf-8"))
    errors = validate(data)
    if errors:
        raise SystemExit("\\n".join(errors))
    print("Validated five distinct 50-second inspection pilots: 10 contiguous shots each.")


if __name__ == "__main__":
    main()
