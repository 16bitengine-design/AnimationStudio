#!/usr/bin/env python3
"""Validate metadata consistency and episode-specific thumbnail briefs for pilot episodes."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "production" / "inspection-pilot-metadata.json"
STOPWORDS = {"the", "a", "an", "that", "of", "to", "and", "in", "on", "is", "as", "with"}


def words(value):
    return {w for w in re.findall(r"[a-z0-9]+", value.lower()) if w not in STOPWORDS}


def validate(data):
    errors = []
    if data.get("publishing") != "disabled":
        errors.append("pilot publishing must remain disabled")
    episodes = data.get("episodes", [])
    expected = {
        "consequence-engine", "feelings-have-physics",
        "civilizations-of-the-impossible", "living-blueprint", "the-unseen-connection",
    }
    if len(episodes) != 5 or {e.get("channel") for e in episodes} != expected:
        errors.append("metadata must cover exactly the five independent channels")
    for episode in episodes:
        channel = episode.get("channel", "<unknown>")
        title = episode.get("title", "")
        description = episode.get("description", "")
        hashtags = episode.get("hashtags", [])
        brief = episode.get("thumbnail_brief", "")
        target_id = episode.get("target_channel_id")
        target_name = episode.get("target_channel_name", "")
        comment = episode.get("comment", "")
        if target_id != channel or not target_name.strip():
            errors.append(f"{channel}: explicit target channel ID and readable channel name are required")
        if episode.get("youtube_channel_id") is not None and not isinstance(episode.get("youtube_channel_id"), str):
            errors.append(f"{channel}: configured YouTube channel ID must be a string or null")
        if not isinstance(comment, str) or len(comment.strip()) < 20:
            errors.append(f"{channel}: a meaningful ready-to-post comment is required")
        shared = words(title) & words(description) & words(" ".join(hashtags))
        if len(shared) < 3:
            errors.append(f"{channel}: title, description and hashtags need at least three shared meaningful words")
        if len(hashtags) < 3 or any(not re.fullmatch(r"#[A-Za-z0-9]+", tag) for tag in hashtags):
            errors.append(f"{channel}: hashtags must be valid and include at least three entries")
        if not title or not description or len(brief) < 80:
            errors.append(f"{channel}: title, description and detailed thumbnail brief are required")
        if "no text" not in brief.lower():
            errors.append(f"{channel}: thumbnail brief must explicitly prevent text overlays")
    return errors


def main():
    data = json.loads(PATH.read_text(encoding="utf-8"))
    errors = validate(data)
    if errors:
        raise SystemExit("\\n".join(errors))
    print("Validated five pilot metadata packages and episode-specific thumbnail briefs.")


if __name__ == "__main__":
    main()
