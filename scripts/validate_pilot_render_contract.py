#!/usr/bin/env python3
"""Validate pilot timing and prevent still-image previews being registered as production."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROOT_TSX = ROOT / "video" / "src" / "Root.tsx"
EPISODES = ROOT / "video" / "src" / "PilotEpisode.tsx"
STORYBOARDS = ROOT / "production" / "inspection-pilot-storyboards.json"
WORKFLOW = ROOT / ".github" / "workflows" / "render-smoke-test.yml"
CHANNELS = {
    "consequence-engine", "feelings-have-physics", "civilizations-of-the-impossible",
    "living-blueprint", "the-unseen-connection",
}


def validate(root_source: str, episode_source: str, storyboards: dict,
             workflow_source: str = "") -> list[str]:
    errors = []
    if not re.search(r'<Composition\s+id="EngineSmokeTest"', root_source):
        errors.append("Remotion root must register the internal EngineSmokeTest composition")
    if "component={EngineSmokeTest}" not in root_source:
        errors.append("EngineSmokeTest must be the component registered by the root")
    if "PilotEpisode" in root_source or any(channel in root_source for channel in CHANNELS):
        errors.append("still-image pilot previews must not be registered as production compositions")
    if "PaperBoatDevelopmentPreview" not in root_source or "component={PaperBoatEpisode}" not in root_source:
        errors.append("the separately labelled animated Paper Boat development preview must be registered")
    if "MotionLayerRegression" not in root_source or "component={MotionLayerRegression}" not in root_source:
        errors.append("the synthetic MotionLayerRegression composition must be registered for pixel-level motion verification")
    if len(re.findall(r"<Composition\b", root_source)) != 3:
        errors.append("only the smoke test, pixel-level motion regression, and explicitly internal Paper Boat development preview may be registered")
    if "staticFile(shotFiles[shotIndex])" not in episode_source or "<Img" not in episode_source:
        errors.append("PilotEpisode preview implementation changed; re-review its animation status")
    if "const shotFrames = 5 * fps" not in episode_source:
        errors.append("pilot preview must allocate exactly five seconds to each storyboard shot")
    if "pilotDurationInFrames = 50 * 30" not in episode_source:
        errors.append("pilot preview duration contract must be 50 seconds at 30fps")
    if workflow_source:
        if "npm run render:smoke" not in workflow_source:
            errors.append("render workflow must explicitly render the internal smoke test")
        if re.search(r"remotion render[^\n]*(?:consequence-engine|feelings-have-physics|civilizations-of-the-impossible|living-blueprint|the-unseen-connection)", workflow_source):
            errors.append("render workflow must not render still-image pilot previews as production")
        if "engine-smoke-test.mp4" not in workflow_source:
            errors.append("render workflow must verify and upload the smoke-test artifact")
    pilots = storyboards.get("pilots", [])
    if {p.get("channel") for p in pilots} != CHANNELS or len(pilots) != 5:
        errors.append("storyboard data must contain exactly the five pilot channels")
    for pilot in pilots:
        shots = pilot.get("shots", [])
        channel = pilot.get("channel", "unknown")
        if len(shots) != 10:
            errors.append(f"{channel}: expected exactly ten shots")
            continue
        for i, shot in enumerate(shots, 1):
            if len(shot) < 2 or shot[0] != f"{i:02d}" or shot[1] != f"{(i-1)*5}-{i*5}":
                errors.append(f"{channel}: shot order or contiguous five-second timing is invalid")
                break
    return errors


def main():
    errors = validate(
        ROOT_TSX.read_text(encoding="utf-8"),
        EPISODES.read_text(encoding="utf-8"),
        json.loads(STORYBOARDS.read_text(encoding="utf-8")),
        WORKFLOW.read_text(encoding="utf-8"),
    )
    if errors:
        raise SystemExit("\n".join(errors))
    print("Validated five 50-second pilot timelines; confirmed only the smoke test and internal Paper Boat development preview are registered; pilot still-image previews remain blocked.")


if __name__ == "__main__":
    main()    if "AtmosphereContinuityRegression" not in root_source or "component={AtmosphereContinuityRegression}" not in root_source:
        errors.append("the rendered atmosphere continuity regression must be registered")
    if len(re.findall(r"<Composition\\b", root_source)) != 4:
        errors.append("only the smoke test, pixel-motion regression, atmosphere-continuity regression, and internal Paper Boat preview may be registered")
    if "staticFile(shotFiles[shotIndex])" not in episode_source or "<Img" not in episode_source:
        errors.append("PilotEpisode preview implementation changed; re-review its animation status")
    if "const shotFrames = 5 * fps" not in episode_source:
        errors.append("pilot preview must allocate exactly five seconds to each storyboard shot")
    if "pilotDurationInFrames = 50 * 30" not in episode_source:
        errors.append("pilot preview duration contract must be 50 seconds at 30fps")
    if workflow_source:
        if "npm run render:smoke" not in workflow_source:
            errors.append("render workflow must explicitly render the internal smoke test")
        if re.search(r"remotion render[^\n]*(?:consequence-engine|feelings-have-physics|civilizations-of-the-impossible|living-blueprint|the-unseen-connection)", workflow_source):
            errors.append("render workflow must not render still-image pilot previews as production")
        if "engine-smoke-test.mp4" not in workflow_source:
            errors.append("render workflow must verify and upload the smoke-test artifact")
    pilots = storyboards.get("pilots", [])
    if {p.get("channel") for p in pilots} != CHANNELS or len(pilots) != 5:
        errors.append("storyboard data must contain exactly the five pilot channels")
    for pilot in pilots:
        shots = pilot.get("shots", [])
        channel = pilot.get("channel", "unknown")
        if len(shots) != 10:
            errors.append(f"{channel}: expected exactly ten shots")
            continue
        for i, shot in enumerate(shots, 1):
            if len(shot) < 2 or shot[0] != f"{i:02d}" or shot[1] != f"{(i-1)*5}-{i*5}":
                errors.append(f"{channel}: shot order or contiguous five-second timing is invalid")
                break
    return errors


def main():
    errors = validate(
        ROOT_TSX.read_text(encoding="utf-8"),
        EPISODES.read_text(encoding="utf-8"),
        json.loads(STORYBOARDS.read_text(encoding="utf-8")),
        WORKFLOW.read_text(encoding="utf-8"),
    )
    if errors:
        raise SystemExit("\n".join(errors))
    print("Validated five 50-second pilot timelines; confirmed only the smoke test and internal Paper Boat development preview are registered; pilot still-image previews remain blocked.")


if __name__ == "__main__":
    main()
