#!/usr/bin/env python3
"""Generate detailed, channel-aware storyboard reference images at $0.

The free anonymous provider does not support dependable image conditioning here.
Continuity is therefore reinforced through a persistent written visual bible and
shot prompts; matching identities are not guaranteed and must be reviewed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_URL = "https://image.pollinations.ai/prompt/"
MIN_INTERVAL_SECONDS = 47
MAX_RETRIES = 2
MAX_IMAGE_BYTES = 20 * 1024 * 1024
USER_AGENT = "AnimationStudio-StoryboardReferences/2.0"

CHANNEL_DIRECTIONS = {
    "consequence-engine": "cinematic tactile cause-and-effect storytelling, grounded spatial geography, expressive close-up details, strong visual causality",
    "feelings-have-physics": "surreal emotional visual storytelling, expressive forms, symbolic environmental transformation, emotion-led colour and atmosphere",
    "civilizations-of-the-impossible": "immersive speculative world-building, monumental scale, distinctive architecture, layered geography and atmospheric depth",
    "living-blueprint": "beautifully engineered visual storytelling, intricate material craft, readable mechanisms, precise structural detail and satisfying transformation",
    "the-unseen-connection": "cinematic atmospheric mystery, controlled visual reveals, recurring motifs, rich shadow and light, meaningful composition",
}


def slug(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-").lower()
    return value or "shot"


def _text(value: object, fallback: str = "Not specified") -> str:
    if isinstance(value, (list, tuple)):
        value = "; ".join(str(item) for item in value if item)
    result = str(value).strip() if value is not None else ""
    return result or fallback


def build_prompt(story: dict, shot: dict) -> str:
    bible = story.get("visual_bible") or {}
    channel = str(story.get("channel_id", ""))
    direction = CHANNEL_DIRECTIONS.get(channel, "distinctive cinematic visual storytelling")
    continuity = _text(shot.get("continuity_notes"))
    anchors = _text(bible.get("continuity_anchors"))
    subject_design = _text(bible.get("hero_subjects"))
    palette = _text(bible.get("palette"), "A deliberate, harmonious cinematic palette")
    lighting = _text(bible.get("lighting"), "Motivated cinematic lighting with dimensional shadows")
    materials = _text(bible.get("materials"), "Tactile, physically convincing material surfaces")
    environment = _text(bible.get("environment"), "A fully realised environment with foreground, middle ground and background")
    art_direction = _text(bible.get("art_direction"), direction)
    start = shot.get("start_seconds", "?")
    end = shot.get("end_seconds", "?")
    return (
        "Create ONE premium-quality cinematic animation concept-art frame for an original short film. "
        "This is a single image, not a storyboard sheet. Vertical portrait 9:16 composition. "
        "VISUAL IDENTITY: " + art_direction + ". Channel storytelling language: " + direction + ". "
        "WORLD AND ENVIRONMENT: " + environment + ". "
        "CHARACTER AND HERO-OBJECT DESIGN: " + subject_design + ". "
        "MATERIAL AND SURFACE CRAFT: " + materials + ". "
        "COLOUR SCRIPT: " + palette + ". "
        "LIGHTING AND ATMOSPHERE: " + lighting + ". "
        "CONTINUITY LOCK: " + anchors + ". "
        "SHOT PURPOSE AND ACTION: " + _text(shot.get("visual_action")) + ". "
        f"STORY CONTEXT: {_text(story.get('logline'))}. "
        f"THIS EXACT MOMENT: {start} to {end} seconds. "
        "COMPOSITION: " + _text(shot.get("composition"), _text(shot.get("camera"), "Cinematic composition")) + ". "
        "CAMERA: " + _text(shot.get("camera")) + ". " + "TRANSITION CONTEXT: " + _text(shot.get("transition")) + ". "
        "MOTION MOMENT: depict a clear readable instant from the action, with believable weight, "
        "gesture, surface response and environmental interaction. "
        "CONTINUITY FOR THIS SHOT: " + continuity + ". "
        "DEPTH AND DETAIL: create a designed foreground, a readable subject plane and a layered background; "
        "use controlled depth, atmospheric perspective, carefully shaped silhouettes, fine material texture, "
        "subtle environmental detail and a strong focal hierarchy. The image should feel art-directed, "
        "emotionally legible and visually rich at phone-screen size, not like generic clip art. "
        "Make the subject large enough to read; use intentional negative space and a clear focal point. "
        "Avoid generic flat vector icons, primitive geometric placeholders, sterile empty backgrounds, "
        "plastic-looking surfaces, muddy lighting, random decorative clutter, inconsistent object design, "
        "unrelated extra characters, captions, typography, logos, watermarks, borders, panels, split screens, "
        "contact sheets, collages, multiple camera views, and imitation of named artists or franchises."
    )


def image_extension(content_type: str, data: bytes) -> str:
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return ".webp"
    raise ValueError(f"Provider did not return a recognised image (content-type: {content_type!r}).")


def fetch_image(prompt: str, timeout: int = 180) -> tuple[bytes, str]:
    url = BASE_URL + urllib.parse.quote(prompt, safe="")
    url += "?width=432&height=768&nologo=true"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "image/*"})
    for attempt in range(MAX_RETRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                content_type = response.headers.get("Content-Type", "")
                data = response.read(MAX_IMAGE_BYTES + 1)
                if len(data) > MAX_IMAGE_BYTES:
                    raise ValueError("Generated image exceeded the 20 MB safety limit.")
                image_extension(content_type, data)
                return data, content_type
        except urllib.error.HTTPError as exc:
            retry_after = exc.headers.get("Retry-After")
            if attempt >= MAX_RETRIES or exc.code not in (402, 429, 503):
                raise RuntimeError(f"Free image provider returned HTTP {exc.code}: {exc.reason}") from exc
            try:
                delay = max(MIN_INTERVAL_SECONDS, min(180, int(retry_after or MIN_INTERVAL_SECONDS)))
            except ValueError:
                delay = MIN_INTERVAL_SECONDS
            print(f"Provider rate-limited the request; waiting {delay}s before retry.", flush=True)
            time.sleep(delay)
    raise RuntimeError("Image generation failed after retries.")


def generate(story_path: Path, output_dir: Path) -> dict:
    story = json.loads(story_path.read_text(encoding="utf-8"))
    shots = story.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ValueError("Story must contain a non-empty shots array.")
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "episode_id": story.get("episode_id", story_path.stem),
        "channel_id": story.get("channel_id"),
        "provider": "Pollinations Classic anonymous image endpoint",
        "provider_url": "https://image.pollinations.ai/",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "image_size_requested": "432x768 (within provider's 768x768 area limit)",
        "free_tier_note": "One image per 45 seconds per IP; availability and limits may change.",
        "identity_consistency_note": "The provider request is text-only; visual-bible descriptions improve consistency but do not guarantee identical characters or props.",
        "asset_role": "reference_only",
        "production_artwork_status": "not_implemented",
        "production_artwork": [],
        "references": [],
    }
    last_request = None
    for index, shot in enumerate(shots):
        shot_id = str(shot.get("shot_id") or f"shot-{index + 1:02d}")
        if last_request is not None:
            wait = MIN_INTERVAL_SECONDS - (time.monotonic() - last_request)
            if wait > 0:
                print(f"Waiting {wait:.1f}s for the free per-IP image limit.", flush=True)
                time.sleep(wait)
        prompt = build_prompt(story, shot)
        print(f"Generating detailed reference {index + 1}/{len(shots)}: {shot_id}", flush=True)
        data, content_type = fetch_image(prompt)
        last_request = time.monotonic()
        ext = image_extension(content_type, data)
        filename = f"{index + 1:02d}-{slug(shot_id)}{ext}"
        (output_dir / filename).write_bytes(data)
        manifest["references"].append({
            "shot_id": shot_id,
            "start_seconds": shot.get("start_seconds"),
            "end_seconds": shot.get("end_seconds"),
            "file": filename,
            "content_type": content_type,
            "prompt": prompt,
        })
    (output_dir / "reference-manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"Generated {len(manifest['references'])} shot references in {output_dir}")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--story", required=True, type=Path, help="Episode story JSON")
    parser.add_argument("--output", default=Path("reference-output"), type=Path)
    args = parser.parse_args()
    try:
        generate(args.story, args.output)
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"REFERENCE GENERATION BLOCKED: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
