#!/usr/bin/env python3
"""Validate a wordless story plan before storyboard/asset production."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CHANNELS = {
    "consequence-engine", "feelings-have-physics",
    "civilizations-of-the-impossible", "living-blueprint",
    "the-unseen-connection",
}


def validate_story(story: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(story, dict):
        return ["Story plan must be a JSON object."]
    required = {"episode_id", "channel_id", "topic_id", "logline", "beats", "shots", "continuity", "mute_test", "causal_chains", "visual_bible", "duration_seconds"}
    missing = sorted(required - set(story))
    if missing:
        errors.append("Missing fields: " + ", ".join(missing))
        return errors
    if not isinstance(story["episode_id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", story["episode_id"]):
        errors.append("episode_id must be a lowercase slug of 3–64 characters.")
    if story["channel_id"] not in CHANNELS:
        errors.append("channel_id is not one of the five configured channels.")
    if not isinstance(story["topic_id"], str) or len(story["topic_id"]) < 3:
        errors.append("topic_id must contain at least 3 characters.")
    if not isinstance(story["logline"], str) or not 20 <= len(story["logline"]) <= 240:
        errors.append("logline must be 20–240 characters.")

    declared = story["duration_seconds"]
    if not isinstance(declared, (int, float)) or not 45 <= declared <= 60:
        errors.append("duration_seconds must be between 45 and 60 seconds.")

    visual_bible = story["visual_bible"]
    visual_fields = ("art_direction", "environment", "palette", "lighting", "materials", "hero_subjects", "continuity_anchors")
    if not isinstance(visual_bible, dict):
        errors.append("visual_bible must be an object describing the episode's visual identity.")
    else:
        for field in visual_fields:
            value = visual_bible.get(field)
            if not isinstance(value, str) or len(value.strip()) < 20:
                errors.append(f"visual_bible.{field} must contain at least 20 characters.")

    beats = story["beats"]
    if not isinstance(beats, list) or not 3 <= len(beats) <= 12:
        errors.append("beats must contain 3–12 episode-specific story beats; no fixed beat count or order is prescribed.")
    else:
        for i, beat in enumerate(beats, 1):
            if not isinstance(beat, dict):
                errors.append(f"Beat {i} must be an object.")
                continue
            name = beat.get("name")
            if not isinstance(name, str) or not 2 <= len(name.strip()) <= 48:
                errors.append(f"Beat {i} needs an episode-specific name of 2–48 characters.")
            if not isinstance(beat.get("visual_action"), str) or len(beat["visual_action"]) < 12:
                errors.append(f"Beat {i} needs a concrete visual_action of at least 12 characters.")
            if not isinstance(beat.get("audience_understands"), str) or len(beat["audience_understands"]) < 8:
                errors.append(f"Beat {i} needs an audience_understands explanation of at least 8 characters.")

    shots = story["shots"]
    if not isinstance(shots, list) or not shots:
        errors.append("shots must be a non-empty episode-specific list; no fixed shot count is prescribed.")
    else:
        expected_start = 0.0
        for i, shot in enumerate(shots, 1):
            if not isinstance(shot, dict):
                errors.append(f"Shot {i} must be an object.")
                continue
            if shot.get("shot_id") != f"shot-{i:02d}":
                errors.append(f"Shot {i} must use ID shot-{i:02d}.")
            start, end = shot.get("start_seconds"), shot.get("end_seconds")
            if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
                errors.append(f"Shot {i} needs numeric start_seconds and end_seconds.")
                continue
            if abs(start - expected_start) > 0.001:
                errors.append(f"Shot {i} must start at {expected_start:g}s with no gaps or overlaps.")
            if end <= start:
                errors.append(f"Shot {i} must end after it starts.")
            for field, minimum in (("visual_action", 12), ("camera", 3), ("transition", 3), ("continuity_notes", 8)):
                value = shot.get(field)
                if not isinstance(value, str) or len(value) < minimum:
                    errors.append(f"Shot {i} needs {field} (minimum {minimum} characters).")
            expected_start = end
        if shots and isinstance(shots[-1], dict) and isinstance(shots[-1].get("end_seconds"), (int, float)):
            duration = shots[-1]["end_seconds"]
            if not 45 <= duration <= 60:
                errors.append(f"Total story duration must be 45–60 seconds; found {duration:g}s.")
            declared_duration = story.get("duration_seconds")
            if not isinstance(declared_duration, (int, float)) or abs(declared_duration - duration) > 0.001:
                errors.append("duration_seconds must match the final shot end timestamp.")

    causal_chains = story["causal_chains"]
    if not isinstance(causal_chains, list) or not causal_chains:
        errors.append("causal_chains must document at least one essential cause-and-effect chain.")
    else:
        known_shots = {
            shot.get("shot_id") for shot in (shots if isinstance(shots, list) else [])
            if isinstance(shot, dict)
        }
        seen_chain_ids: set[str] = set()
        for i, chain in enumerate(causal_chains, 1):
            if not isinstance(chain, dict):
                errors.append(f"Causal chain {i} must be an object.")
                continue
            chain_id = chain.get("id")
            if not isinstance(chain_id, str) or not chain_id.strip() or chain_id in seen_chain_ids:
                errors.append(f"Causal chain {i} needs a unique non-empty id.")
            else:
                seen_chain_ids.add(chain_id)
            for field in ("cause", "effect"):
                value = chain.get(field)
                if not isinstance(value, str) or len(value.strip()) < 12:
                    errors.append(f"Causal chain {i} needs a clear {field} statement.")
            for field in ("visible_evidence", "effect_evidence"):
                refs = chain.get(field)
                if not isinstance(refs, list) or not refs or any(ref not in known_shots for ref in refs):
                    errors.append(f"Causal chain {i} {field} must reference existing shot IDs.")
            if "delayed_result" in chain:
                value = chain.get("delayed_result")
                refs = chain.get("result_evidence")
                if not isinstance(value, str) or len(value.strip()) < 12:
                    errors.append(f"Causal chain {i} delayed_result must explain the later outcome.")
                if not isinstance(refs, list) or not refs or any(ref not in known_shots for ref in refs):
                    errors.append(f"Causal chain {i} result_evidence must reference existing shot IDs.")
            if "independence_rule" in chain and (
                not isinstance(chain["independence_rule"], str) or len(chain["independence_rule"].strip()) < 12
            ):
                errors.append(f"Causal chain {i} independence_rule must clearly state what it does not cause.")

    continuity = story["continuity"]
    if not isinstance(continuity, list):
        errors.append("continuity must be an array; include only continuity rules that matter to this story.")
    else:
        for i, item in enumerate(continuity, 1):
            if not isinstance(item, dict) or not isinstance(item.get("element"), str) or len(item["element"]) < 2 or not isinstance(item.get("rule"), str) or len(item["rule"]) < 8:
                errors.append(f"Continuity rule {i} needs an element and a rule.")

    ambient = story.get("ambient_continuity", [])
    if not isinstance(ambient, list):
        errors.append("ambient_continuity must be an array when supplied.")
    elif ambient:
        known_shots = {
            shot.get("shot_id") for shot in (shots if isinstance(shots, list) else [])
            if isinstance(shot, dict)
        }
        for i, item in enumerate(ambient, 1):
            if not isinstance(item, dict):
                errors.append(f"Ambient continuity {i} must be an object.")
                continue
            if not isinstance(item.get("element"), str) or not item["element"].strip():
                errors.append(f"Ambient continuity {i} needs an element name.")
            if item.get("required") is not True:
                errors.append(f"Ambient continuity {i} must explicitly set required=true.")
            refs = item.get("coverage_shots")
            if not isinstance(refs, list) or refs != [shot.get("shot_id") for shot in shots if isinstance(shot, dict)]:
                errors.append(f"Ambient continuity {i} coverage_shots must cover every shot in order without gaps.")
            for field in ("visual_behavior", "audio_behavior"):
                value = item.get(field)
                if not isinstance(value, str) or len(value.strip()) < 20:
                    errors.append(f"Ambient continuity {i} needs a detailed {field}.")

    notes = story.get("notes", [])
    if not isinstance(notes, list):
        errors.append("notes must be an array when supplied; use [] or omit it for zero notes.")
    elif len(notes) > 1:
        errors.append("An episode may contain zero or one note only; more than one note is prohibited.")
    else:
        for i, note in enumerate(notes, 1):
            if not isinstance(note, dict):
                errors.append(f"Note {i} must be an object.")
                continue
            for field, minimum in (("message", 1), ("sender", 1), ("recipient", 1),
                                   ("narrative_purpose", 12), ("recipient_response", 12)):
                value = note.get(field)
                if not isinstance(value, str) or len(value.strip()) < minimum:
                    errors.append(f"Note {i} needs {field} (minimum {minimum} characters).")
            if note.get("written_reply_allowed") is not False:
                errors.append(f"Note {i} violates one-way communication: written_reply_allowed must be false.")
            if note.get("spoken_words_allowed") is not False:
                errors.append(f"Note {i} violates wordless storytelling: spoken_words_allowed must be false.")
            vocalisations = note.get("nonverbal_vocalisations", [])
            if not isinstance(vocalisations, list) or any(not isinstance(sound, str) or not sound.strip() for sound in vocalisations):
                errors.append(f"Note {i} nonverbal_vocalisations must be an array of descriptive nonverbal sounds.")

    audio_policy = story.get("audio_policy")
    if audio_policy is not None:
        if not isinstance(audio_policy, dict):
            errors.append("audio_policy must be an object when supplied.")
        else:
            for field in ("spoken_words_allowed", "dialogue_allowed", "voiceover_allowed"):
                if audio_policy.get(field) is not False:
                    errors.append(f"audio_policy.{field} must be false.")
            if audio_policy.get("nonverbal_vocalisations_allowed") is not True:
                errors.append("audio_policy.nonverbal_vocalisations_allowed must be true.")
            if audio_policy.get("muted_story_comprehension_required") is not True:
                errors.append("audio_policy.muted_story_comprehension_required must be true.")

    mute = story["mute_test"]
    if not isinstance(mute, dict) or mute.get("essential_plot_is_visual") is not True or not isinstance(mute.get("test_notes"), str) or len(mute["test_notes"]) < 20:
        errors.append("mute_test must confirm the plot is visual and include at least 20 characters of test notes.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story_file", type=Path, help="Path to a story-plan JSON file")
    args = parser.parse_args()
    try:
        story = json.loads(args.story_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"STORY VALIDATION ERROR: {exc}", file=sys.stderr)
        return 2
    errors = validate_story(story)
    if errors:
        print("Story plan rejected:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Story plan passed: {story['episode_id']} ({story['channel_id']}, {story['shots'][-1]['end_seconds']}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
