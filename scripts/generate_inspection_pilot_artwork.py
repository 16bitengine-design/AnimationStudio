#!/usr/bin/env python3
"""Generate review-only pilot artwork through Cloudflare Workers AI.

This deliberately does NOT approve rights, integrate artwork into Remotion, or
mark any asset production-ready. Human review is required before those gates.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

MODEL = "@cf/black-forest-labs/flux-2-klein-4b"
MODEL_URL = "https://developers.cloudflare.com/workers-ai/models/flux-2-klein-4b/"
MODEL_LICENSE_URL = "https://huggingface.co/black-forest-labs/FLUX.2-klein-4B"
WIDTH, HEIGHT = 1080, 1920
MAX_RESPONSE_BYTES = 25 * 1024 * 1024


def seed_for_shot(base_seed: int, channel: str, shot_id: str) -> int:
    """Return a stable but shot-specific seed for reproducible visual variety."""
    return base_seed + sum(ord(char) for char in channel) + int(shot_id)


def multipart(fields: dict[str, str], files: dict[str, bytes]) -> tuple[bytes, str]:
    boundary = "----AnimationStudioBoundary7MA4YWxkTrZu0gW"
    chunks: list[bytes] = []
    for key, value in fields.items():
        chunks.extend([
            f"--{boundary}\r\n".encode(),
            f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode(),
            value.encode("utf-8"),
            b"\r\n",
        ])
    for key, value in files.items():
        chunks.extend([
            f"--{boundary}\r\n".encode(),
            f'Content-Disposition: form-data; name="{key}"; filename="{key}.jpg"\r\n'.encode(),
            b"Content-Type: image/jpeg\r\n\r\n",
            value,
            b"\r\n",
        ])
    chunks.append(f"--{boundary}--\r\n".encode())
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def reference_bytes(path: Path) -> bytes:
    with Image.open(path) as image:
        image = image.convert("RGB")
        image.thumbnail((512, 512), Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=88, optimize=True)
        return buffer.getvalue()


def decode_response(data: bytes, content_type: str) -> bytes:
    if data.startswith(b"\xff\xd8\xff") or data.startswith(b"\x89PNG\r\n\x1a\n"):
        return data
    try:
        payload = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Unexpected model response ({content_type}); not an image or JSON.") from exc
    if isinstance(payload, dict):
        if isinstance(payload.get("result"), dict):
            payload = payload["result"]
        encoded = payload.get("image") if isinstance(payload, dict) else None
        if isinstance(encoded, str):
            return base64.b64decode(encoded)
    raise RuntimeError(f"Model response did not contain image bytes (content-type: {content_type}).")


def reference_files(anchor: Path | None, previous: Path | None) -> dict[str, bytes]:
    """Build non-duplicated reference inputs for episode and adjacent-shot continuity."""
    files: dict[str, bytes] = {}
    if anchor and anchor.is_file():
        files["input_image_0"] = reference_bytes(anchor)
    if previous and previous.is_file():
        same_as_anchor = anchor is not None and previous.resolve() == anchor.resolve()
        if not same_as_anchor:
            files["input_image_1"] = reference_bytes(previous)
    return files


def generate(prompt: str, anchor: Path | None, previous: Path | None, seed: int,
             account: str, token: str) -> bytes:
    # Reinforce exact shot action so the model does not return a generic mood image.
    reinforced_prompt = (
        "Create one finished cinematic storyboard frame, not a poster or mood board. "
        "The exact physical action and named objects in the shot description are the "
        "main subject and must be plainly visible and recognisable. If the description "
        "names a specific object, depict that exact object rather than a similar-looking "
        "post, plank, prop or background feature. Show the described contact, movement "
        "or cause-and-effect clearly; do not imply an action that is not visible. "
        "Do not replace the action with a generic scene, symbolic substitute, unrelated "
        "character portrait, or establishing view. Keep the camera close enough that "
        "the action is readable on a phone screen. "
        "Preserve the episode visual design and continuity shown in supplied references. "
        "Render crisp high-detail materials, clean well-defined edges, controlled fine texture, "
        "clear silhouette separation, natural high-dynamic-range lighting and rich but restrained "
        "color. Keep the main subject sharply focused; avoid haze, muddy detail, grain, noise, "
        "compression artifacts, soft focus, plastic surfaces, oversharpening halos and excessive "
        "micro-detail. Maintain physically coherent anatomy, perspective, object geometry and "
        "mechanical connections. Use one dominant focal action and ensure it remains readable "
        "when viewed small on a phone. "
        "No typography, captions, logos, watermarks, borders, panels or collage. "
        "SHOT DESCRIPTION: " + prompt
    )
    fields = {
        "prompt": reinforced_prompt,
        "width": str(WIDTH),
        "height": str(HEIGHT),
        "seed": str(seed),
        "guidance": "3.5",
    }
    files = reference_files(anchor, previous)
    body, content_type = multipart(fields, files)
    url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{MODEL}"
    request = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": content_type,
                 "Accept": "image/jpeg, application/json"},
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=240) as response:
                data = response.read(MAX_RESPONSE_BYTES + 1)
                if len(data) > MAX_RESPONSE_BYTES:
                    raise RuntimeError("Model response exceeded 25 MB.")
                return decode_response(data, response.headers.get("Content-Type", ""))
        except urllib.error.HTTPError as exc:
            detail = exc.read(3000).decode("utf-8", errors="replace")
            if exc.code == 429 and attempt < 3:
                retry = exc.headers.get("Retry-After", "60")
                try:
                    delay = max(30, min(300, int(retry)))
                except ValueError:
                    delay = 60
                print(f"Rate limited; waiting {delay}s.", flush=True)
                time.sleep(delay)
                continue
            raise RuntimeError(f"Cloudflare Workers AI returned HTTP {exc.code}: {detail}") from exc
    raise RuntimeError("Generation failed after rate-limit retries.")


def validate_briefs(briefs: dict, channel: str | None, episode_id: str | None) -> list[dict]:
    shots = briefs.get("shots", [])
    if not isinstance(shots, list) or not 1 <= len(shots) <= 50:
        count = len(shots) if isinstance(shots, list) else "invalid"
        raise ValueError(f"Expected between 1 and 50 shot briefs; found {count}.")
    required = {"channel", "shot_id", "artwork_direction", "episode_id"}
    if any(not isinstance(shot, dict) or not required.issubset(shot) for shot in shots):
        raise ValueError("Every shot brief must include episode_id, channel, shot_id and artwork_direction.")
    identities = []
    for shot in shots:
        if not all(str(shot.get(key, "")).strip() for key in required):
            raise ValueError("Artwork brief identity and prompt fields must be non-empty.")
        identities.append((str(shot["episode_id"]), str(shot["channel"]), str(shot["shot_id"]).zfill(2)))
    if len(set(identities)) != len(identities):
        raise ValueError("Artwork briefs contain duplicate episode/channel/shot identities.")
    selected = [shot for shot in shots if (not channel or str(shot["channel"]) == channel) and (not episode_id or str(shot["episode_id"]) == episode_id)]
    if channel and episode_id and not selected:
        raise ValueError("No briefs found for the requested channel and episode.")
    return selected


def write_manifest(path: Path, manifest: dict) -> None:
    """Atomically persist progress so interrupted runs can safely resume."""
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--briefs", type=Path, default=Path("production/inspection-pilot-artwork-briefs.json"))
    parser.add_argument("--output", type=Path, default=Path("artwork-review"))
    parser.add_argument("--limit", type=int, default=50, help="Maximum number of new images to generate.")
    parser.add_argument("--resume-existing", action="store_true", help="Resume from artwork-review/review-manifest.json.")
    parser.add_argument("--channel", choices=["consequence-engine", "feelings-have-physics", "civilizations-of-the-impossible", "living-blueprint", "the-unseen-connection"], help="Generate artwork for one channel.")
    parser.add_argument("--episode-id", help="Restrict generation to one episode; output is isolated by episode ID.")
    parser.add_argument("--replace-channel", action="store_true", help="Replace existing review images for the selected channel; the downloaded prior artifact remains unchanged.")
    parser.add_argument("--seed", type=int, default=24122026)
    parser.add_argument("--validate-only", action="store_true", help="Validate briefs without credentials or provider calls.")
    args = parser.parse_args()

    try:
        briefs = json.loads(args.briefs.read_text(encoding="utf-8"))
        shots = validate_briefs(briefs, args.channel, args.episode_id)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Invalid artwork briefs: {exc}", file=sys.stderr)
        return 2
    if args.validate_only:
        print("Artwork briefs validated. No credentials required and no provider calls made.")
        return 0

    account = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    if not account or not token:
        print("Set CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN secrets.", file=sys.stderr)
        return 2
    if not 1 <= args.limit <= 50:
        print("--limit must be between 1 and 50.", file=sys.stderr)
        return 2
    if args.replace_channel and not args.channel:
        print("--replace-channel requires --channel.", file=sys.stderr)
        return 2

    # Load and verify a prior review batch when resuming. Existing assets remain
    # unapproved; this only avoids paying to regenerate already-created images.
    args.output.mkdir(parents=True, exist_ok=True)
    existing_assets: list[dict] = []
    anchors: dict[str, Path] = {}
    previous: dict[str, Path] = {}
    manifest_path = args.output / "review-manifest.json"
    if args.resume_existing and manifest_path.is_file():
        prior = json.loads(manifest_path.read_text(encoding="utf-8"))
        if prior.get("model") != MODEL or not isinstance(prior.get("assets"), list):
            print("Existing review manifest is not compatible with this generator.", file=sys.stderr)
            return 2
        existing_assets = prior["assets"]
        if args.replace_channel:
            retained = []
            for item in existing_assets:
                if isinstance(item, dict) and str(item.get("channel", "")) == args.channel and (not args.episode_id or str(item.get("episode_id", "")) == args.episode_id):
                    old_path = (args.output / Path(str(item.get("file", "")))).resolve()
                    if args.output.resolve() not in old_path.parents:
                        print("Unsafe path in prior review manifest.", file=sys.stderr)
                        return 2
                    if old_path.is_file():
                        old_path.unlink()
                else:
                    retained.append(item)
            existing_assets = retained
        for item in existing_assets:
            if not isinstance(item, dict):
                print("Existing review manifest contains an invalid asset entry.", file=sys.stderr)
                return 2
            channel = str(item.get("channel", ""))
            episode_id = str(item.get("episode_id", "inspection-pilot"))
            shot_id = str(item.get("shot_id", "")).zfill(2)
            relative = Path(str(item.get("file", "")))
            asset_path = (args.output / relative).resolve()
            if args.output.resolve() not in asset_path.parents or not asset_path.is_file():
                print(f"Existing asset is missing or unsafe: {relative}", file=sys.stderr)
                return 2
            digest = hashlib.sha256(asset_path.read_bytes()).hexdigest()
            if digest != item.get("sha256"):
                print(f"Existing asset hash mismatch: {relative}", file=sys.stderr)
                return 2
            group = f"{channel}/{episode_id}"
            item["_shot_order"] = int(shot_id)
            if group not in anchors or int(shot_id) < int(anchors[group].stem.split("-")[-1]):
                anchors[group] = asset_path
            if group not in previous or int(shot_id) > int(previous[group].stem.split("-")[-1]):
                previous[group] = asset_path

    existing_ids = {(str(item.get("episode_id", "inspection-pilot")), str(item.get("channel")), str(item.get("shot_id")).zfill(2)) for item in existing_assets}
    by_channel: dict[str, list[dict]] = {}
    for shot in shots:
        if args.channel and str(shot["channel"]) != args.channel:
            continue
        episode_id = str(shot.get("episode_id", "inspection-pilot"))
        if args.episode_id and episode_id != args.episode_id:
            continue
        key = (episode_id, str(shot["channel"]), str(shot["shot_id"]).zfill(2))
        if key not in existing_ids:
            by_channel.setdefault(f"{shot['channel']}/{episode_id}", []).append(shot)
    selected: list[dict] = []
    while len(selected) < args.limit:
        added = False
        for channel_shots in by_channel.values():
            if channel_shots and len(selected) < args.limit:
                selected.append(channel_shots.pop(0))
                added = True
        if not added:
            break

    manifest = {
        "version": 1,
        "status": "generated_pending_human_review_not_approved_or_integrated",
        "model": MODEL,
        "model_documentation": MODEL_URL,
        "model_license_reference": MODEL_LICENSE_URL,
        "generation_provider": "Cloudflare Workers AI",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "requested_dimensions": f"{WIDTH}x{HEIGHT}",
        "final_dimensions": "1080x1920 (native model output; no upscaling)",
        "rights_notice": "Model licence reference is not a substitute for reviewing provider terms, third-party rights, prompts, and each output. No asset is rights-approved by this script.",
        "assets": [{k: v for k, v in item.items() if k != "_shot_order"} for item in existing_assets],
    }
    if not selected:
        print("All requested review images already exist; nothing new to generate.")
        write_manifest(manifest_path, manifest)
        return 0

    # Persist the verified prior batch before making any provider calls. This
    # also ensures an interrupted first batch leaves a valid resumable manifest.
    write_manifest(manifest_path, manifest)
    try:
        for index, shot in enumerate(selected, start=1):
            channel = str(shot["channel"])
            episode_id = str(shot.get("episode_id", "inspection-pilot"))
            shot_id = str(shot["shot_id"]).zfill(2)
            folder = args.output / channel / episode_id
            folder.mkdir(parents=True, exist_ok=True)
            filename = f"shot-{shot_id}.jpg"
            target = folder / filename
            prompt = str(shot["artwork_direction"])
            print(f"[{index}/{len(selected)}] {channel} shot {shot_id}", flush=True)
            raw = generate(prompt, anchors.get(f"{channel}/{episode_id}"), previous.get(f"{channel}/{episode_id}"),
                           seed_for_shot(args.seed, f"{channel}/{episode_id}", shot_id), account, token)
            with Image.open(io.BytesIO(raw)) as image:
                if image.size != (WIDTH, HEIGHT):
                    raise RuntimeError(
                        f"Model returned {image.width}x{image.height}; "
                        f"required native output is {WIDTH}x{HEIGHT}."
                    )
                image.convert("RGB").save(
                    target, format="JPEG", quality=96, subsampling=0, optimize=True
                )
            group = f"{channel}/{episode_id}"
            if group not in anchors:
                anchors[group] = target
            previous[group] = target
            digest = hashlib.sha256(target.read_bytes()).hexdigest()
            manifest["assets"].append({
                "episode_id": episode_id, "channel": channel, "shot_id": shot_id, "file": f"{channel}/{episode_id}/{filename}",
                "sha256": digest, "source_url": MODEL_URL,
                "creator": "Black Forest Labs FLUX.2 klein 4B model, served by Cloudflare Workers AI",
                "license": "Apache-2.0 model licence reference; generated output/provider terms require separate review",
                "license_url": MODEL_LICENSE_URL,
                "commercial_use": False, "rights_reviewed": False,
                "consumed_by_renderer": False, "status": "generated_pending_human_review",
            })
            write_manifest(manifest_path, manifest)
        write_manifest(manifest_path, manifest)
        print(f"Generated {len(manifest['assets'])} review-only images. No production approval granted.")
        return 0
    except Exception as exc:
        print(f"ARTWORK GENERATION FAILED: {exc}", file=sys.stderr)
        (args.output / "partial-generation-error.txt").write_text(str(exc) + "\n", encoding="utf-8")
        write_manifest(manifest_path, manifest)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
