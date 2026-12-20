#!/usr/bin/env python3
"""Reject missing, corrupt, undersized, or near-duplicate storyboard reference images."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

MIN_WIDTH = 432
MIN_HEIGHT = 768
DUPLICATE_MAE_THRESHOLD = 0.5


def image_signature(path: Path) -> Image.Image:
    with Image.open(path) as source:
        source.verify()
    with Image.open(path) as source:
        if source.width < MIN_WIDTH or source.height < MIN_HEIGHT:
            raise ValueError(
                f"{path.name} is {source.width}x{source.height}; minimum is "
                f"{MIN_WIDTH}x{MIN_HEIGHT}."
            )
        return source.convert("L").resize((32, 32), Image.Resampling.LANCZOS)


def validate(story_path: Path, manifest_path: Path) -> list[str]:
    errors: list[str] = []
    story = json.loads(story_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    shots = story.get("shots", [])
    refs = manifest.get("references", [])
    expected = [shot.get("shot_id") for shot in shots]
    actual = [ref.get("shot_id") for ref in refs]

    if actual != expected:
        errors.append("Reference manifest must contain exactly one image for every storyboard shot, in shot order.")
    if len({ref.get("shot_id") for ref in refs}) != len(refs):
        errors.append("Reference manifest contains duplicate shot IDs.")

    signatures: list[tuple[str, Image.Image]] = []
    for ref in refs:
        shot_id = str(ref.get("shot_id", "unknown"))
        filename = ref.get("file")
        if not isinstance(filename, str) or not filename:
            errors.append(f"{shot_id}: missing image filename.")
            continue
        path = manifest_path.parent / filename
        if not path.is_file():
            errors.append(f"{shot_id}: image file does not exist: {filename}.")
            continue
        try:
            signatures.append((shot_id, image_signature(path)))
        except Exception as exc:
            errors.append(f"{shot_id}: invalid reference image: {exc}")

    for index, (left_id, left) in enumerate(signatures):
        for right_id, right in signatures[index + 1:]:
            mae = ImageStat.Stat(ImageChops.difference(left, right)).mean[0]
            if mae <= DUPLICATE_MAE_THRESHOLD:
                errors.append(
                    f"{left_id} and {right_id} are near-duplicate images "
                    f"(32x32 grayscale mean difference {mae:.3f}); each shot needs distinct artwork."
                )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--story", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    args = parser.parse_args()
    try:
        errors = validate(args.story, args.manifest)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"REFERENCE VALIDATION ERROR: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("Storyboard reference validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Storyboard references passed: every shot has distinct, readable artwork.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
