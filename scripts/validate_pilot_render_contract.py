#!/usr/bin/env python3
"""Check that Remotion registrations match the five 50-second storyboard pilots."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROOT_TSX = ROOT / "video" / "src" / "Root.tsx"
EPISODES = ROOT / "video" / "src" / "PilotEpisode.tsx"
STORYBOARDS = ROOT / "production" / "inspection-pilot-storyboards.json"
CHANNELS = {
    "consequence-engine",
    "feelings-have-physics",
    "civilizations-of-the-impossible",
    "living-blueprint",
    "the-unseen-connection",
}


def validate(root_source: str, episode_source: str, storyboards: dict) -> list[str]:
    errors = []
    registered = set(re.findall(r"^  '([^']+)',$", root_source, re.MULTILINE))
    if registered != CHANNELS:
        errors.append("Remotion channel registrations must exactly match the five pilot channels")
    if 'durationInFrames={1500}' not in root_source:
        errors.append("each pilot composition must be configured for 1500 frames")
    if 'fps={30}' not in root_source or 'width={1080}' not in root_source or 'height={1920}' not in root_source:
        errors.append("pilot compositions must be 1080x1920 at 30fps (9:16)")
    if 'length: 10' not in root_source:
        errors.append("each pilot composition must map exactly ten ordered shot files")
    if 'const shotDurationInSeconds = 5' not in episode_source:
        errors.append("renderer shot duration must be five seconds")
    if 'pilotDurationInFrames = 50 * 30' not in episode_source:
        errors.append("renderer duration contract must be 50 seconds at 30fps")
    pilots = storyboards.get("pilots", [])
    if {p.get("channel") for p in pilots} != CHANNELS or len(pilots) != 5:
        errors.append("storyboard pilots do not match the five registered channels")
    for pilot in pilots:
        shots = pilot.get("shots", [])
        if len(shots) != 10:
            errors.append(f"{pilot.get('channel')}: expected ten shots")
            continue
        for i, shot in enumerate(shots, 1):
            if shot[0] != f"{i:02d}" or shot[1] != f"{(i-1)*5}-{i*5}":
                errors.append(f"{pilot.get('channel')}: shot order or contiguous five-second timing is invalid")
                break
    return errors


def main():
    errors = validate(
        ROOT_TSX.read_text(encoding="utf-8"),
        EPISODES.read_text(encoding="utf-8"),
        json.loads(STORYBOARDS.read_text(encoding="utf-8")),
    )
    if errors:
        raise SystemExit("\\n".join(errors))
    print("Validated five Remotion pilots: 1080x1920, 30fps, 50 seconds, ten contiguous five-second shots each.")


if __name__ == "__main__":
    main()
