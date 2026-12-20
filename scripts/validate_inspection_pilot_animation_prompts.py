#!/usr/bin/env python3
"""Validate one image-to-video and synchronised audio prompt for every pilot shot."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / "production" / "inspection-pilot-storyboards.json"
PROMPTS = ROOT / "production" / "inspection-pilot-animation-prompts.json"
REQUIRED = (
    "animation_prompt", "environmental_motion_prompt", "camera_prompt",
    "sound_effects_prompt", "music_prompt", "audio_mix_prompt",
    "continuity_requirements", "previous_shot_link", "next_shot_link",
)


def validate(story, prompts):
    expected = {
        (pilot["channel"], shot[0], shot[1])
        for pilot in story.get("pilots", [])
        for shot in pilot.get("shots", [])
    }
    entries = prompts.get("shots", [])
    actual = [(x.get("channel"), x.get("shot_id"), x.get("time_range_seconds")) for x in entries]
    errors = []
    if len(entries) != len(expected) or set(actual) != expected or len(actual) != len(set(actual)):
        errors.append(f"animation prompts must cover exactly the {len(expected)} unique storyboard shots and timings")
    contract = prompts.get("generation_contract", {})
    if contract.get("each_image_gets_its_own_video_prompt") is not True:
        errors.append("each image must have its own image-to-video prompt")
    if contract.get("each_shot_gets_its_own_sound_effects_and_music_prompts") is not True:
        errors.append("each shot must have its own sound-effects and music prompts")
    if contract.get("parallax_or_camera_motion_alone_is_not_animation") is not True:
        errors.append("camera-only/parallax-only output must not qualify as animation")
    for item in entries:
        key = f'{item.get("channel")}/{item.get("shot_id")}'
        for field in REQUIRED:
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f"{key}: missing required {field}")
        prompt = item.get("animation_prompt", "").lower()
        if prompt and not any(word in prompt for word in ("animate", "motion", "moving")):
            errors.append(f"{key}: animation prompt does not require actual subject motion")
        if item.get("generation_status") != "prompt_ready_not_generated":
            errors.append(f"{key}: generation status must not imply a video exists")
        if item.get("audio_generation_status") != "prompt_ready_not_generated":
            errors.append(f"{key}: audio status must not imply audio exists")
    return errors


def main():
    story = json.loads(STORY.read_text(encoding="utf-8"))
    prompts = json.loads(PROMPTS.read_text(encoding="utf-8"))
    errors = validate(story, prompts)
    if errors:
        raise SystemExit("\n".join(errors))
    print("Validated 50 per-image animation prompts and shot-specific audio/music plans; no generated media is claimed.")


if __name__ == "__main__":
    main()
