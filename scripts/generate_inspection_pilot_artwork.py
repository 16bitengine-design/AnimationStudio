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
WIDTH, HEIGHT = 768, 1365
MAX_RESPONSE_BYTES = 25 * 1024 * 1024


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


def generate(prompt: str, anchor: Path | None, previous: Path | None, seed: int,
             account: str, token: str) -> bytes:
    fields = {
        "prompt": prompt + " Maintain the same established visual design and art direction as the supplied reference images. Do not add text.",
        "width": str(WIDTH),
        "height": str(HEIGHT),
        "seed": str(seed),
        "guidance": "3.5",
    }
    files: dict[str, bytes] = {}
    if anchor and anchor.is_file():
        files["input_image_0"] = reference_bytes(anchor)
    if previous and previous.is_file():
        files["input_image_1"] = reference_bytes(previous)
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--briefs", type=Path, default=Path("production/inspection-pilot-artwork-briefs.json"))
    parser.add_argument("--output", type=Path, default=Path("artwork-review"))
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--seed", type=int, default=24122026)
    args = parser.parse_args()

    account = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    if not account or not token:
        print("Set CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN secrets.", file=sys.stderr)
        return 2
    briefs = json.loads(args.briefs.read_text(encoding="utf-8"))
    shots = briefs.get("shots", [])
    if not shots or len(shots) != 50:
        print(f"Expected exactly 50 shot briefs; found {len(shots)}.", file=sys.stderr)
        return 2
    if not 1 <= args.limit <= 50:
        print("--limit must be between 1 and 50.", file=sys.stderr)
        return 2

    # Interleave channels so a small test batch covers every channel instead
    # of spending the whole quota on the first channel in the source file.
    by_channel: dict[str, list[dict]] = {}
    for shot in shots:
        by_channel.setdefault(str(shot["channel"]), []).append(shot)
    selected: list[dict] = []
    while len(selected) < args.limit:
        added = False
        for channel_shots in by_channel.values():
            if channel_shots and len(selected) < args.limit:
                selected.append(channel_shots.pop(0))
                added = True
        if not added:
            break

    args.output.mkdir(parents=True, exist_ok=True)
    anchors: dict[str, Path] = {}
    previous: dict[str, Path] = {}
    manifest = {
        "version": 1,
        "status": "generated_pending_human_review_not_approved_or_integrated",
        "model": MODEL,
        "model_documentation": MODEL_URL,
        "model_license_reference": MODEL_LICENSE_URL,
        "generation_provider": "Cloudflare Workers AI",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "requested_dimensions": f"{WIDTH}x{HEIGHT}",
        "final_dimensions": "1080x1920 (Lanczos upscale from generated source)",
        "rights_notice": "Model licence reference is not a substitute for reviewing provider terms, third-party rights, prompts, and each output. No asset is rights-approved by this script.",
        "assets": [],
    }

    try:
        for index, shot in enumerate(selected, start=1):
            channel = str(shot["channel"])
            shot_id = str(shot["shot_id"]).zfill(2)
            folder = args.output / channel
            folder.mkdir(parents=True, exist_ok=True)
            filename = f"shot-{shot_id}.jpg"
            target = folder / filename
            prompt = str(shot["artwork_direction"])
            print(f"[{index}/{args.limit}] {channel} shot {shot_id}", flush=True)
            raw = generate(prompt, anchors.get(channel), previous.get(channel),
                           args.seed + sum(ord(c) for c in channel), account, token)
            with Image.open(io.BytesIO(raw)) as image:
                image = image.convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS)
                image.save(target, format="JPEG", quality=94, optimize=True)
            if channel not in anchors:
                anchors[channel] = target
            previous[channel] = target
            digest = hashlib.sha256(target.read_bytes()).hexdigest()
            manifest["assets"].append({
                "channel": channel, "shot_id": shot_id, "file": f"{channel}/{filename}",
                "sha256": digest, "source_url": MODEL_URL,
                "creator": "Black Forest Labs FLUX.2 klein 4B model, served by Cloudflare Workers AI",
                "license": "Apache-2.0 model licence reference; generated output/provider terms require separate review",
                "license_url": MODEL_LICENSE_URL,
                "commercial_use": False, "rights_reviewed": False,
                "consumed_by_renderer": False, "status": "generated_pending_human_review",
            })
        (args.output / "review-manifest.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"Generated {len(manifest['assets'])} review-only images. No production approval granted.")
        return 0
    except Exception as exc:
        print(f"ARTWORK GENERATION FAILED: {exc}", file=sys.stderr)
        (args.output / "partial-generation-error.txt").write_text(str(exc) + "\n", encoding="utf-8")
        (args.output / "review-manifest.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
