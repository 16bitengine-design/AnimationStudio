#!/usr/bin/env python3
"""Generate one free visual storyboard reference per shot.

Uses Pollinations' anonymous Classic image endpoint. No API key, paid credits,
external Python packages, or local GPU are required. The provider currently
limits this route to one image per 45 seconds per IP, so requests are paced.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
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
USER_AGENT = "AnimationStudio-StoryboardReferences/1.0"


def slug(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-").lower()
    return value or "shot"


def build_prompt(story: dict, shot: dict) -> str:
    continuity = " ".join(str(x) for x in shot.get("continuity_notes", []) if x)
    if isinstance(shot.get("continuity_notes"), str):
        continuity = shot["continuity_notes"]
    return (
        "Create a polished cinematic storyboard reference image, not a finished video frame. "
        "Single clear composition, vertical 9:16 framing, readable silhouette and action, "
        "intentional lighting, coherent spatial layout, rich visual detail. "
        "This is an original visual concept; do not imitate a named artist or existing franchise. "
        f"Story premise: {story.get('logline', '')}. "
        f"Shot timeline: {shot.get('start_seconds', '?')}s to {shot.get('end_seconds', '?')}s. "
        f"Shot action: {shot.get('visual_action', '')}. "
        f"Camera and framing: {shot.get('camera', 'cinematic composition')}. "
        f"Transition context: {shot.get('transition', '')}. "
        f"Continuity constraints: {continuity}. "
        "Show only this shot's moment. Avoid captions, lettering, logos, watermarks, "
        "comic panels, contact sheets, borders, split screens, or multiple camera views."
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
        "provider": "Pollinations Classic anonymous image endpoint",
        "provider_url": "https://image.pollinations.ai/",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "image_size_requested": "432x768 (within provider's 768x768 area limit)",
        "free_tier_note": "One image per 45 seconds per IP; availability and limits may change.",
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
        print(f"Generating reference {index + 1}/{len(shots)}: {shot_id}", flush=True)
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
