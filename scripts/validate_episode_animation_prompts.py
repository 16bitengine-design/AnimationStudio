#!/usr/bin/env python3
"""Validate episode-specific animation prompts against their canonical storyboard."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED_PROMPTS = (
    "animation_prompt",
    "environmental_motion_prompt",
    "camera_prompt",
    "sound_effects_prompt",
    "music_prompt",
    "audio_mix_prompt",
)


def validate(story: dict, prompts: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(story, dict) or not isinstance(prompts, dict):
        return ["Story and animation prompts must both be JSON objects."]

    for field in ("episode_id", "channel_id", "shots", "duration_seconds"):
        if field not in story:
            errors.append(f"Story is missing {field}.")
    if errors:
        return errors
    if prompts.get("episode_id") != story.get("episode_id"):
        errors.append("Animation prompt episode_id must match the storyboard.")
    if prompts.get("channel_id") != story.get("channel_id"):
        errors.append("Animation prompt channel_id must match the storyboard.")

    contract = prompts.get("global_contract")
    if not isinstance(contract, dict):
        errors.append("global_contract must be an object.")
        contract = {}
    if contract.get("subject_motion_required") is not True:
        errors.append("Global contract must require actual subject motion.")
    if contract.get("camera_motion_alone_is_not_animation") is not True:
        errors.append("Global contract must reject camera-only animation.")
    if contract.get("continuous_rain_required") is True:
        # Episodes without rain may omit this flag; rainy episodes must retain it.
        ambient = story.get("ambient_continuity", [])
        rain_required = any(
            isinstance(item, dict) and item.get("required") is True
            and "rain" in str(item.get("element", "")).lower()
            for item in ambient if isinstance(ambient, list)
        )
        if not rain_required:
            errors.append("Rain continuity is enabled but the storyboard has no required rain element.")

    storyboard_shots = story.get("shots")
    prompt_shots = prompts.get("shots")
    if not isinstance(storyboard_shots, list) or not isinstance(prompt_shots, list):
        return errors + ["Both storyboard shots and prompt shots must be arrays."]
    expected = {}
    for shot in storyboard_shots:
        if not isinstance(shot, dict):
            errors.append("Every storyboard shot must be an object.")
            continue
        shot_id = shot.get("shot_id")
        start, end = shot.get("start_seconds"), shot.get("end_seconds")
        if not isinstance(shot_id, str) or not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
            errors.append("Every storyboard shot needs an ID and numeric start/end times.")
            continue
        expected[shot_id] = f"{start:g}-{end:g}"

    seen: set[str] = set()
    for item in prompt_shots:
        if not isinstance(item, dict):
            errors.append("Every animation prompt entry must be an object.")
            continue
        shot_id = item.get("shot_id")
        if not isinstance(shot_id, str) or shot_id not in expected:
            errors.append(f"Unknown animation prompt shot ID: {shot_id!r}.")
            continue
        if shot_id in seen:
            errors.append(f"Duplicate animation prompt for {shot_id}.")
        seen.add(shot_id)
        if item.get("time_range_seconds") != expected[shot_id]:
            errors.append(f"{shot_id}: time range must match storyboard ({expected[shot_id]}).")
        for field in REQUIRED_PROMPTS:
            value = item.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{shot_id}: missing {field}.")
        animation = str(item.get("animation_prompt", "")).lower()
        if not any(term in animation for term in ("animate", "motion", "moves", "moving")):
            errors.append(f"{shot_id}: animation prompt must explicitly require motion.")
        if item.get("generation_status") != "prompt_ready_not_generated":
            errors.append(f"{shot_id}: video generation status must remain prompt_ready_not_generated.")
        if item.get("audio_generation_status") != "prompt_ready_not_generated":
            errors.append(f"{shot_id}: audio generation status must remain prompt_ready_not_generated.")
        if contract.get("continuous_rain_required") is True:
            environment = str(item.get("environmental_motion_prompt", "")).lower()
            if "rain" not in environment or not any(term in environment for term in ("continuous", "never disappear", "never stop")):
                errors.append(f"{shot_id}: environmental prompt must preserve continuous rain.")

    missing = sorted(set(expected) - seen)
    if missing:
        errors.append("Missing animation prompts for storyboard shots: " + ", ".join(missing))
    if len(prompt_shots) != len(expected):
        errors.append(f"Expected exactly {len(expected)} animation prompts; found {len(prompt_shots)}.")
    if prompts.get("status") != "prompt_specification_only_generation_not_started":
        errors.append("Prompt manifest status must not imply media has been generated.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story", type=Path)
    parser.add_argument("prompts", type=Path)
    args = parser.parse_args()
    try:
        story = json.loads(args.story.read_text(encoding="utf-8"))
        prompts = json.loads(args.prompts.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return 2
    errors = validate(story, prompts)
    if errors:
        print("EPISODE ANIMATION PROMPTS REJECTED:")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print(f"Validated {len(prompts['shots'])} episode-specific animation/audio prompts; no media generation is claimed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
