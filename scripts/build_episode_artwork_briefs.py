#!/usr/bin/env python3
"""Build episode-scoped review-only artwork briefs from an episode storyboard."""
import argparse
import json
from pathlib import Path

def build(story):
    shots = story.get("shots", [])
    episode_id = story.get("episode_id")
    channel = story.get("channel_id")
    bible = story.get("visual_bible", {})
    if not episode_id or not channel or not 9 <= len(shots) <= 12:
        raise ValueError("Episode must have an ID, channel ID and 9–12 storyboard shots.")
    if [x.get("shot_id") for x in shots] != [f"shot-{i:02d}" for i in range(1, len(shots)+1)]:
        raise ValueError("Shot IDs must be sequential and match storyboard order.")
    visual_identity = " ".join(str(bible.get(k, "")) for k in ("art_direction", "environment", "palette", "lighting", "materials", "hero_subjects"))
    continuity = " ".join(str(x.get("rule", "")) for x in story.get("continuity", []))
    result = []
    for shot in shots:
        start, end = shot.get("start_seconds"), shot.get("end_seconds")
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)) or end <= start:
            raise ValueError(f"Invalid timing for {shot.get('shot_id')}")
        action = shot.get("visual_action", "").strip()
        if not action:
            raise ValueError(f"Missing visual action for {shot.get('shot_id')}")
        direction = (
            f'Create one original cinematic vertical 9:16 frame for episode "{episode_id}". '
            f'Visual identity: {visual_identity}. Exact action: {action} '
            f'Shot continuity: {shot.get("continuity_notes", "")} '
            f'Episode continuity: {continuity} '
            "Make the physical action and named objects unmistakably readable at phone size. "
            "Preserve character, prop, environment, weather and screen-direction continuity. "
            "No typography, captions, logos, watermarks, borders, panels or collage."
        )
        result.append({"episode_id": episode_id, "channel": channel,
            "shot_id": shot["shot_id"].replace("shot-", ""),
            "time_range_seconds": f"{start}-{end}", "visual_identity": visual_identity,
            "scene_action": action, "continuity_requirement": shot.get("continuity_notes", ""),
            "artwork_direction": direction})
    return {"version": 1, "status": "briefs_only_not_generated_not_approved",
            "episode_id": episode_id, "channel_id": channel, "shots": result}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--episode-dir", type=Path, required=True)
    p.add_argument("--output", type=Path)
    a=p.parse_args()
    story=json.loads((a.episode_dir/"story.json").read_text(encoding="utf-8"))
    data=build(story)
    target=a.output or a.episode_dir/"artwork-briefs.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\\n", encoding="utf-8")
    print(f"Created {len(data['shots'])} episode-scoped review briefs: {target}")

if __name__=="__main__": main()
