#!/usr/bin/env python3
"""Package three quality-approved episodes and their manual-upload materials into one ZIP.

The manifest is intentionally produced only after rendering and QA. This tool never
uploads or publishes anything. All referenced files must exist inside the repository.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANNEL_NAMES = {
    "consequence-engine": "Consequence Engine",
    "feelings-have-physics": "Feelings Have Physics",
    "civilizations-of-the-impossible": "Civilizations of the Impossible",
    "living-blueprint": "Living Blueprint",
    "the-unseen-connection": "The Unseen Connection",
}
STOPWORDS = {"the", "a", "an", "that", "of", "to", "and", "in", "on", "is", "as", "with", "for", "this", "after", "when"}


def meaningful_words(value: str) -> set[str]:
    return {word for word in re.findall(r"[a-z0-9]+", value.lower()) if word not in STOPWORDS}


def safe_repo_file(value: object, label: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: file path is required")
    path = (ROOT / value).resolve()
    if ROOT.resolve() not in path.parents:
        raise ValueError(f"{label}: file path must remain inside the repository")
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"{label}: file is missing or empty: {value}")
    return path


def validate_manifest(data: dict) -> list[str]:
    errors: list[str] = []
    episodes = data.get("episodes")
    if data.get("delivery_status") != "ready" or not isinstance(episodes, list) or len(episodes) != 3:
        return ["Delivery manifest must be ready and contain exactly three completed episodes."]
    seen: set[str] = set()
    for index, episode in enumerate(episodes, 1):
        if not isinstance(episode, dict):
            errors.append(f"Episode {index}: entry must be an object.")
            continue
        channel = episode.get("target_channel_id")
        label = episode.get("target_channel_name")
        if channel not in CHANNEL_NAMES or label != CHANNEL_NAMES.get(channel):
            errors.append(f"Episode {index}: target channel ID and channel name must match a registered channel.")
        if channel in seen:
            errors.append(f"Episode {index}: daily package must not contain duplicate channel assignments.")
        seen.add(channel)
        if episode.get("status") != "ready":
            errors.append(f"Episode {index}: episode must be marked ready.")
        if episode.get("technical_qa") != "passed":
            errors.append(f"Episode {index}: technical QA must pass.")
        if episode.get("creative_qa") != "passed":
            errors.append(f"Episode {index}: creative QA must pass.")
        title = episode.get("title", "")
        description = episode.get("description", "")
        hashtags = episode.get("hashtags", [])
        comment = episode.get("comment", "")
        shared = meaningful_words(title) & meaningful_words(description) & meaningful_words(" ".join(hashtags) if isinstance(hashtags, list) else "")
        if len(shared) < 3:
            errors.append(f"Episode {index}: title, description and hashtags need at least three shared meaningful words.")
        if not isinstance(hashtags, list) or len(hashtags) < 3 or any(not isinstance(tag, str) or not re.fullmatch(r"#[A-Za-z0-9]+", tag) for tag in hashtags):
            errors.append(f"Episode {index}: provide at least three valid hashtags.")
        if not all(isinstance(value, str) and value.strip() for value in (title, description, comment)):
            errors.append(f"Episode {index}: title, description and ready-to-post comment are required.")
        for field in ("video_file", "thumbnail_file"):
            try:
                safe_repo_file(episode.get(field), f"Episode {index} {field}")
            except ValueError as exc:
                errors.append(str(exc))
    if len(seen) != 3:
        errors.append("The three daily episodes must target three distinct registered channels.")
    return errors


def package(data: dict, output: Path) -> Path:
    errors = validate_manifest(data)
    if errors:
        raise ValueError("\n".join(errors))
    date = str(data.get("production_date", ""))
    if not re.fullmatch(r"20\d{2}-\d{2}-\d{2}", date):
        raise ValueError("production_date must use YYYY-MM-DD (Uganda local date).")
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    temp_root = ROOT / "out" / "daily-delivery"
    if temp_root.exists():
        import shutil
        shutil.rmtree(temp_root)
    temp_root.mkdir(parents=True)
    readme = [
        f"AnimationStudio daily delivery — {date} (Uganda, EAT)",
        "Three completed videos. Upload each folder to its named YouTube channel manually.",
        "No files in this package have been uploaded or published.",
        "",
    ]
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for index, episode in enumerate(data["episodes"], 1):
            channel = episode["target_channel_id"]
            folder = f"{index:02d}_{channel}"
            video = safe_repo_file(episode["video_file"], f"{folder} video")
            thumbnail = safe_repo_file(episode["thumbnail_file"], f"{folder} thumbnail")
            metadata = {
                "target_channel_id": channel,
                "target_channel_name": episode["target_channel_name"],
                "youtube_channel_id": episode.get("youtube_channel_id"),
                "title": episode["title"],
                "description": episode["description"],
                "hashtags": episode["hashtags"],
                "comment": episode["comment"],
                "production_date": date,
            }
            archive.write(video, f"{folder}/video.mp4")
            archive.write(thumbnail, f"{folder}/thumbnail.jpg")
            archive.writestr(f"{folder}/upload-metadata.json", json.dumps(metadata, indent=2, ensure_ascii=False) + "\n")
            archive.writestr(f"{folder}/comment.txt", episode["comment"].strip() + "\n")
            readme.extend([
                f"{index}. {episode['target_channel_name']} ({channel})",
                f"   Title: {episode['title']}",
                f"   Files: {folder}/video.mp4, thumbnail.jpg, upload-metadata.json, comment.txt",
                "",
            ])
        archive.writestr("README.txt", "\n".join(readme))
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "production" / "daily-delivery-manifest.json")
    parser.add_argument("--output", type=Path, default=ROOT / "out" / "AnimationStudio_Daily_Pack.zip")
    args = parser.parse_args()
    try:
        data = json.loads(args.manifest.read_text(encoding="utf-8"))
        result = package(data, args.output)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"DAILY DELIVERY BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(f"Created manual-upload package: {result} ({result.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
