#!/usr/bin/env python3
"""Validate genuinely separable, independently animatable scene-layer manifests."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

from PIL import Image

REQUIRED_ROLES = {"background", "environment"}
SUBJECT_ROLES = {"subject", "prop"}
MOTION_CHANNELS = {"position", "rotation", "scale"}
# Reject token one-pixel alpha tricks while remaining permissive for sparse overlays.
MIN_ALPHA_COVERAGE = 0.001


def validate(manifest_path: Path) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Cannot read scene-layer manifest: {exc}"]

    if not isinstance(data, dict):
        return ["Scene-layer manifest root must be a JSON object."]
    if data.get("status") == "template_not_assets":
        return ["Template manifests are not production assets."]
    if data.get("production_ready") is not True:
        errors.append("production_ready must be true only after real layer assets are complete.")
    if not isinstance(data.get("episode_id"), str) or not data["episode_id"].strip():
        errors.append("episode_id is required.")
    if not isinstance(data.get("shot_id"), str) or not data["shot_id"].strip():
        errors.append("shot_id is required.")
    composition = data.get("composition")
    if not isinstance(composition, dict):
        errors.append("composition must declare width, height, and fps.")
    else:
        for field, expected in (("width", 1080), ("height", 1920), ("fps", 30)):
            if composition.get(field) != expected:
                errors.append(f"composition.{field} must be {expected}.")
    if data.get("duration_seconds") != 5:
        errors.append("Each pilot shot must be exactly five seconds.")

    layers = data.get("layers")
    if not isinstance(layers, list) or len(layers) < 3:
        return errors + ["At least three independent layers are required per shot."]
    ids: set[str] = set()
    files: set[str] = set()
    roles: set[str] = set()
    content_hashes: set[str] = set()
    has_subject = False
    for index, layer in enumerate(layers):
        prefix = f"layers[{index}]"
        if not isinstance(layer, dict):
            errors.append(f"{prefix} must be an object.")
            continue
        layer_id, role, filename = layer.get("layer_id"), layer.get("role"), layer.get("file")
        if not isinstance(layer_id, str) or not layer_id.strip() or layer_id in ids:
            errors.append(f"{prefix}: layer_id must be nonempty and unique.")
        else:
            ids.add(layer_id)
        if not isinstance(role, str) or role not in REQUIRED_ROLES | SUBJECT_ROLES | {"foreground"}:
            errors.append(f"{prefix}: unsupported layer role {role!r}.")
        else:
            roles.add(role)
            has_subject = has_subject or role in SUBJECT_ROLES
        if not isinstance(filename, str) or not filename.strip() or filename in files:
            errors.append(f"{prefix}: file must be nonempty and unique.")
            continue
        files.add(filename)
        image_path = (manifest_path.parent / filename).resolve()
        if manifest_path.parent.resolve() not in image_path.parents:
            errors.append(f"{prefix}: layer file must remain inside the manifest directory.")
            continue
        if image_path.suffix.lower() not in {".png", ".webp"}:
            errors.append(f"{prefix}: layer files must be PNG or WebP.")
        if not image_path.is_file():
            errors.append(f"{prefix}: missing layer file {filename!r}.")
        else:
            try:
                with Image.open(image_path) as image:
                    image.verify()
                with Image.open(image_path) as image:
                    if image.size != (1080, 1920):
                        errors.append(f"{prefix}: layer must be 1080x1920; got {image.size}.")
                    if role != "background" and layer.get("intentional_bleed") is not True:
                        if image.mode in {"RGBA", "LA"}:
                            alpha_bbox = image.getchannel("A").getbbox()
                        elif image.mode == "RGB":
                            alpha_bbox = (0, 0, image.width, image.height)
                        else:
                            alpha_bbox = None
                        if alpha_bbox is None:
                            errors.append(f"{prefix}: layer has no visible pixels to bound.")
                        else:
                            left, top, right, bottom = alpha_bbox
                            bounds_keyframes = layer.get("motion_keyframes") or [{"frame": 0, "x": 0, "y": 0}]
                            for key_index, keyframe in enumerate(bounds_keyframes):
                                if not isinstance(keyframe, dict):
                                    continue
                                x, y = keyframe.get("x", 0), keyframe.get("y", 0)
                                rotation_degrees = keyframe.get("rotation", 0)
                                scale = keyframe.get("scale", 1)
                                raw_values = (x, y, rotation_degrees, scale)
                                if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
                                       for v in raw_values) or scale <= 0:
                                    continue
                                rotation = math.radians(rotation_degrees)
                                corners = []
                                for px, py in ((left, top), (right, top), (right, bottom), (left, bottom)):
                                    dx, dy = (px - 540) * scale, (py - 960) * scale
                                    corners.append((
                                        540 + x + dx * math.cos(rotation) - dy * math.sin(rotation),
                                        960 + y + dx * math.sin(rotation) + dy * math.cos(rotation),
                                    ))
                                min_x, max_x = min(p[0] for p in corners), max(p[0] for p in corners)
                                min_y, max_y = min(p[1] for p in corners), max(p[1] for p in corners)
                                if min_x < 0 or min_y < 0 or max_x > 1080 or max_y > 1920:
                                    errors.append(
                                        f"{prefix}: visible layer bounds leave the 1080x1920 composition "
                                        f"at keyframe {key_index}; set intentional_bleed=true only for a deliberate edge bleed."
                                    )
                                    break
                    alpha_required = role != "background" or layer.get("alpha_required") is True
                    if alpha_required:
                        if image.mode not in {"RGBA", "LA"}:
                            errors.append(f"{prefix}: non-background layer must preserve an alpha channel.")
                        else:
                            alpha = image.getchannel("A")
                            histogram = alpha.histogram()
                            pixel_count = image.width * image.height
                            transparent_fraction = histogram[0] / pixel_count
                            visible_fraction = (pixel_count - histogram[0]) / pixel_count
                            if transparent_fraction < MIN_ALPHA_COVERAGE:
                                errors.append(
                                    f"{prefix}: transparent alpha coverage is below "
                                    f"{MIN_ALPHA_COVERAGE:.1%}; a token transparent pixel is not a separated layer."
                                )
                            if visible_fraction < MIN_ALPHA_COVERAGE:
                                errors.append(
                                    f"{prefix}: visible alpha coverage is below "
                                    f"{MIN_ALPHA_COVERAGE:.1%}; the layer contains too little visible content."
                                )
                    digest = hashlib.sha256(image_path.read_bytes()).hexdigest()
                    if layer.get("sha256") != digest:
                        errors.append(f"{prefix}: SHA-256 does not match layer file.")
                    if digest in content_hashes:
                        errors.append(f"{prefix}: duplicate image content; independent layers must be distinct assets.")
                    content_hashes.add(digest)
            except Exception as exc:
                errors.append(f"{prefix}: invalid image: {exc}")
        keyframes = layer.get("motion_keyframes")
        if role == "background" and keyframes is None:
            keyframes = []  # Background plates may remain static unless movement is motivated.
        if not isinstance(keyframes, list) or (role != "background" and len(keyframes) < 2) or (keyframes and len(keyframes) < 2):
            errors.append(f"{prefix}: moving layers require at least two authored motion_keyframes.")
        elif keyframes:
            previous_frame = None
            tracks = {name: [] for name in ("x", "y", "rotation", "scale", "opacity", "deformation")}
            for key_index, keyframe in enumerate(keyframes):
                key_prefix = f"{prefix}.motion_keyframes[{key_index}]"
                if not isinstance(keyframe, dict):
                    errors.append(f"{key_prefix} must be an object.")
                    continue
                values = {}
                for name, default in (("frame", None), ("x", None), ("y", None),
                                      ("rotation", 0), ("scale", 1), ("opacity", 1), ("deformation", 0)):
                    value = keyframe.get(name, default)
                    if name == "frame" and name not in keyframe:
                        errors.append(f"{key_prefix}.frame is required.")
                        continue
                    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                        errors.append(f"{key_prefix}.{name} must be a finite number.")
                        continue
                    values[name] = value
                    if name != "frame":
                        tracks[name].append(value)
                frame_value = values.get("frame")
                if frame_value is not None:
                    if not float(frame_value).is_integer():
                        errors.append(f"{key_prefix}.frame must be a whole-number frame index.")
                    elif not 0 <= frame_value < 150:
                        errors.append(f"{key_prefix}.frame must be within the five-second shot (0–149).")
                    if previous_frame is not None and frame_value <= previous_frame:
                        errors.append(f"{prefix}: motion_keyframes must have strictly increasing frames.")
                    previous_frame = frame_value
                if values.get("scale", 1) <= 0:
                    errors.append(f"{key_prefix}.scale must be greater than zero.")
                if not 0 <= values.get("opacity", 1) <= 1:
                    errors.append(f"{key_prefix}.opacity must be between 0 and 1.")
            if role != "background" and all(len(values) == len(keyframes) for values in tracks.values()):
                if not any(len(set(values)) > 1 for values in tracks.values()):
                    errors.append(f"{prefix}: authored keyframes must produce visible layer motion; static tracks are not animation.")

        channels = layer.get("motion_channels")
        if channels is not None:
            if not isinstance(channels, list) or any(channel not in MOTION_CHANNELS for channel in channels):
                errors.append(f"{prefix}: motion_channels may contain only supported channels: {sorted(MOTION_CHANNELS)}.")
        if role == "background" and not keyframes:
            if channels not in (None, []):
                errors.append(f"{prefix}: a static background cannot declare motion channels.")
        else:
            if not isinstance(channels, list) or not channels:
                errors.append(f"{prefix}: at least one actual layer motion channel is required.")
            elif isinstance(channels, list) and keyframes:
                channel_tracks = {
                    "position": ("x", "y"),
                    "rotation": ("rotation",),
                    "scale": ("scale",),
                }
                for channel in channels:
                    tracks_for_channel = channel_tracks.get(channel, ())
                    if not any(len(set(tracks[name])) > 1 for name in tracks_for_channel):
                        errors.append(
                            f"{prefix}: declared motion channel {channel!r} has no changing keyframe values."
                        )
        if not isinstance(layer.get("animation_prompt"), str) or len(layer["animation_prompt"].strip()) < 30:
            errors.append(f"{prefix}: specific animation_prompt (30+ characters) is required.")
        for field in ("source_url", "creator", "license", "license_url"):
            if not isinstance(layer.get(field), str) or not layer[field].strip():
                errors.append(f"{prefix}: provenance field {field!r} is required.")
        if layer.get("commercial_use") is not True or layer.get("rights_reviewed") is not True:
            errors.append(f"{prefix}: explicit commercial permission and completed rights review are required.")

    if "background" not in roles:
        errors.append("A distinct background layer is required.")
    if "environment" not in roles and "foreground" not in roles:
        errors.append("A distinct environment or foreground layer is required.")
    if not has_subject:
        errors.append("At least one independently movable subject or story-critical prop layer is required.")
    if not isinstance(data.get("camera_prompt"), str) or not data["camera_prompt"].strip():
        errors.append("camera_prompt is required but does not count as layer motion.")
    if not isinstance(data.get("audio_prompt"), str) or len(data["audio_prompt"].strip()) < 30:
        errors.append("A shot-specific audio_prompt is required.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    args = parser.parse_args()
    errors = validate(args.manifest)
    if errors:
        print("Scene-layer production gate blocked:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("Scene-layer manifest passed structural, asset, motion, and rights checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
