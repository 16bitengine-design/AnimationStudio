#!/usr/bin/env python3
"""Package three quality-approved episodes and their manual-upload materials into one ZIP.

The manifest is intentionally produced only after rendering and QA. This tool never
uploads or publishes anything. All referenced files must exist inside the repository.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import zipfile

from PIL import Image
from scripts.validate_artwork_review import validate as validate_artwork_review
from scripts.validate_episode_originality_delivery import validate as validate_episode_originality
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


def validate_video(path: Path, label: str) -> list[str]:
    """Use ffprobe to reject placeholder, malformed, or incorrectly sized MP4 files."""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries",
             "format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate",
             "-of", "json", str(path)],
            check=True, capture_output=True, text=True, timeout=30,
        )
        probe = json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError) as exc:
        return [f"{label}: ffprobe could not verify the rendered MP4: {exc}"]
    streams = probe.get("streams", [])
    videos = [stream for stream in streams if stream.get("codec_type") == "video"]
    if len(videos) != 1:
        return [f"{label}: MP4 must contain exactly one video stream."]
    stream = videos[0]
    errors = []
    if stream.get("codec_name") != "h264":
        errors.append(f"{label}: video codec must be H.264.")
    if (stream.get("width"), stream.get("height")) != (1080, 1920):
        errors.append(f"{label}: video must be 1080x1920 vertical.")
    if stream.get("avg_frame_rate") != "30/1":
        errors.append(f"{label}: video frame rate must be 30 fps.")
    try:
        duration = float(probe.get("format", {}).get("duration", 0))
    except (TypeError, ValueError):
        duration = 0
    if not 45 <= duration <= 60:
        errors.append(f"{label}: video duration must be 45–60 seconds; got {duration:.3f}s.")
    return errors


def validate_thumbnail(path: Path, label: str) -> list[str]:
    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            if image.format != "JPEG" or image.width < 1080 or image.height < 1920:
                return [f"{label}: thumbnail must be a valid JPEG at least 1080x1920."]
    except Exception as exc:
        return [f"{label}: thumbnail is not a valid image: {exc}"]
    return []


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
        originality_fields = ("story_file", "originality_comparison_file", "originality_review_file")
        try:
            originality_paths = [safe_repo_file(episode.get(field), f"Episode {index} {field}") for field in originality_fields]
            originality_errors = validate_episode_originality(
                originality_paths[0], originality_paths[1], originality_paths[2], ROOT / "episodes"
            )
            errors.extend(f"Episode {index} originality: {message}" for message in originality_errors)
        except ValueError as exc:
            errors.append(f"Episode {index}: originality gate failed: {exc}")
        review_path_value = episode.get("artwork_review_file")
        try:
            review_path = safe_repo_file(review_path_value, f"Episode {index} artwork_review_file")
            review_data = json.loads(review_path.read_text(encoding="utf-8"))
            reviews = review_data.get("reviews") if isinstance(review_data, dict) else None
            story_data = json.loads(originality_paths[0].read_text(encoding="utf-8"))
            if not isinstance(story_data, dict) or not isinstance(story_data.get("episode_id"), str) or not story_data["episode_id"].strip():
                errors.append(f"Episode {index}: storyboard must be a JSON object with a non-empty episode_id.")
                expected_episode_id = None
            else:
                expected_episode_id = story_data["episode_id"]
            if not isinstance(reviews, list) or len(reviews) != 10:
                errors.append(f"Episode {index}: exactly ten individually approved artwork review records are required.")
            else:
                expected_shots = {f"{shot:02d}" for shot in range(1, 11)}
                seen_shots = set()
                for review in reviews:
                    if not isinstance(review, dict):
                        errors.append(f"Episode {index}: each artwork review record must be an object.")
                        continue
                    errors.extend(f"Episode {index} artwork: {message}" for message in validate_artwork_review(review, ROOT))
                    if review.get("channel") != channel:
                        errors.append(f"Episode {index}: artwork review channel does not match target channel.")
                    if review.get("episode_id") != expected_episode_id:
                        errors.append(f"Episode {index}: artwork review episode ID does not match the storyboard.")
                    seen_shots.add(str(review.get("shot_id", "")).zfill(2))
                if seen_shots != expected_shots or len(seen_shots) != len(reviews):
                    errors.append(f"Episode {index}: artwork reviews must cover shots 01 through 10 exactly once, without duplicates.")
        except (ValueError, OSError, json.JSONDecodeError, TypeError) as exc:
            errors.append(f"Episode {index}: artwork review gate failed: {exc}")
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
        try:
            video = safe_repo_file(episode.get("video_file"), f"Episode {index} video_file")
            errors.extend(validate_video(video, f"Episode {index} video"))
        except ValueError as exc:
            errors.append(str(exc))
        try:
            thumbnail = safe_repo_file(episode.get("thumbnail_file"), f"Episode {index} thumbnail_file")
            errors.extend(validate_thumbnail(thumbnail, f"Episode {index} thumbnail"))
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
