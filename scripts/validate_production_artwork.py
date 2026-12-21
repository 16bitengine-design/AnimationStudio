#!/usr/bin/env python3
"""Require every storyboard shot to use approved artwork in the final renderer."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from PIL import Image


def validate(story_path: Path, manifest_path: Path, renderer_path: Path) -> list[str]:
    story = json.loads(story_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    renderer = renderer_path.read_text(encoding="utf-8")
    shots = story.get("shots", [])
    artwork = manifest.get("production_artwork", [])
    errors: list[str] = []

    if not isinstance(artwork, list) or len(artwork) != len(shots):
        errors.append(
            "Production artwork must contain exactly one renderer-consumed asset entry "
            "for every storyboard shot; reference-only images do not qualify."
        )
        return errors

    expected_ids = [shot.get("shot_id") for shot in shots]
    actual_ids = [item.get("shot_id") for item in artwork if isinstance(item, dict)]
    if actual_ids != expected_ids:
        errors.append("Production artwork entries must match every storyboard shot in exact order.")

    seen_files: set[str] = set()
    for item in artwork:
        if not isinstance(item, dict):
            errors.append("Every production artwork entry must be an object.")
            continue
        shot_id = str(item.get("shot_id", "unknown"))
        filename = item.get("file")
        asset_path = item.get("renderer_asset_path")
        if not isinstance(filename, str) or not filename:
            errors.append(f"{shot_id}: production artwork is missing its file.")
        elif Path(filename).is_absolute() or ".." in Path(filename).parts:
            errors.append(f"{shot_id}: artwork file path must remain inside the manifest directory.")
        elif filename in seen_files:
            errors.append(f"{shot_id}: production artwork file is reused; provide shot-specific artwork.")
        else:
            seen_files.add(filename)
            image_path = manifest_path.parent / filename
            if not image_path.is_file():
                errors.append(f"{shot_id}: production artwork file does not exist: {filename}.")
            else:
                resolved_image = image_path.resolve()
                if not resolved_image.is_relative_to(manifest_path.parent.resolve()):
                    errors.append(f"{shot_id}: artwork path escapes the manifest directory.")
                else:
                    try:
                        with Image.open(resolved_image) as image:
                            image.verify()
                        with Image.open(resolved_image) as image:
                            if (image.width, image.height) != (1080, 1920):
                                errors.append(
                                    f"{shot_id}: artwork is {image.width}x{image.height}; "
                                    "exact production size is 1080x1920."
                                )
                            if image.mode != "RGB":
                                errors.append(
                                    f"{shot_id}: artwork mode is {image.mode}; production mode must be RGB."
                                )
                    except Exception as exc:
                        errors.append(f"{shot_id}: production artwork is not a valid image: {exc}")
        for field in ("source_url", "creator", "license", "license_url", "sha256"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f"{shot_id}: provenance field {field!r} is required.")
        if item.get("commercial_use") is not True:
            errors.append(f"{shot_id}: commercial-use permission must be explicitly true.")
        if item.get("rights_reviewed") is not True:
            errors.append(f"{shot_id}: item-level rights review must be confirmed.")
        if isinstance(filename, str) and filename and (manifest_path.parent / filename).is_file():
            digest = hashlib.sha256((manifest_path.parent / filename).read_bytes()).hexdigest()
            if item.get("sha256") != digest:
                errors.append(f"{shot_id}: SHA-256 does not match the production artwork file.")
        if item.get("consumed_by_renderer") is not True:
            errors.append(f"{shot_id}: artwork is not confirmed as consumed by the final renderer.")
        if not isinstance(asset_path, str) or not asset_path.strip():
            errors.append(f"{shot_id}: renderer_asset_path is required.")
        else:
            escaped = re.escape(asset_path)
            if not re.search(r"staticFile\(['\"]" + escaped + r"['\"]\)", renderer):
                errors.append(
                    f"{shot_id}: renderer source does not load {asset_path!r} through staticFile()."
                )

    if manifest.get("production_artwork_status") != "approved_and_integrated":
        errors.append("Production artwork status must be approved_and_integrated before rendering.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--story", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--renderer", required=True, type=Path)
    args = parser.parse_args()
    try:
        errors = validate(args.story, args.manifest, args.renderer)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"PRODUCTION ARTWORK VALIDATION ERROR: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("Production artwork gate blocked rendering:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Production artwork gate passed: all storyboard shots use integrated artwork.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
