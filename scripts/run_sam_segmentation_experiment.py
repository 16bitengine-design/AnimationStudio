#!/usr/bin/env python3
"""Run one promptable SAM object-mask experiment; outputs remain unapproved."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

MODEL = "sam"
MODEL_LICENSE_URL = "https://github.com/facebookresearch/segment-anything"
WRAPPER_LICENSE_URL = "https://github.com/danielgatis/rembg/blob/main/LICENSE.txt"
MIN_COVERAGE = 0.001


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_points(path: Path, image_size: tuple[int, int]) -> tuple[str, list[dict[str, Any]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Prompt JSON root must be an object.")
    object_id = data.get("object_id")
    if (not isinstance(object_id, str)
            or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", object_id)
            or ".." in object_id):
        raise ValueError("object_id must be a safe lowercase filename slug (1-64 characters).")
    width, height = image_size
    prompts: list[dict[str, Any]] = []
    for field, label in (("positive", 1), ("negative", 0)):
        points = data.get(field, [])
        if not isinstance(points, list):
            raise ValueError(f"{field} must be a list of [x, y] pairs.")
        for point in points:
            if (not isinstance(point, list) or len(point) != 2
                    or any(isinstance(v, bool) or not isinstance(v, (int, float))
                           or not math.isfinite(v) or not float(v).is_integer()
                           for v in point)):
                raise ValueError(f"Invalid {field} point: {point!r}; coordinates must be finite integers.")
            x, y = point
            if not (0 <= x < width and 0 <= y < height):
                raise ValueError(f"Point {(x, y)} is outside image bounds {width}x{height}.")
            prompts.append({"type": "point", "label": label, "data": [x, y]})
    if not any(item["label"] == 1 for item in prompts):
        raise ValueError("At least one positive point is required to identify the object.")
    return object_id, prompts


def make_preview(source: Image.Image, cutout: Image.Image, path: Path) -> None:
    width, height = source.size
    tile = 32
    checker = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(checker)
    for y in range(0, height, tile):
        for x in range(0, width, tile):
            if (x // tile + y // tile) % 2:
                draw.rectangle((x, y, x + tile - 1, y + tile - 1), fill=(190, 190, 190))
    checker.paste(cutout, (0, 0), cutout.getchannel("A"))
    checker.save(path, format="JPEG", quality=92)



def _package_version() -> str:
    try:
        return importlib.metadata.version("rembg")
    except importlib.metadata.PackageNotFoundError:
        return "not-installed-test-stub"


def process_image(
    input_path: Path,
    prompts_path: Path,
    output_dir: Path,
    *,
    session_factory=None,
    remove_fn=None,
    model_dir: Path | None = None,
    model_name: str = "sam",
) -> dict[str, Any]:
    with Image.open(input_path) as opened:
        source = opened.convert("RGB")
    object_id, prompts = parse_points(prompts_path, source.size)

    if session_factory is None or remove_fn is None:
        from rembg import new_session, remove
        session_factory = session_factory or new_session
        remove_fn = remove_fn or remove

    output_dir.mkdir(parents=True, exist_ok=True)
    if model_name not in {"sam", "isnet-general-use"}:
        raise ValueError("model_name must be sam or isnet-general-use.")
    if model_name == "sam":
        session = session_factory(model_name, sam_quant=True)
        mask = remove_fn(source, session=session, only_mask=True,
                         sam_quant=True, sam_prompt=prompts)
    else:
        # IS-Net is an automatic foreground baseline, not a prompted single-object mask.
        session = session_factory(model_name)
        mask = remove_fn(source, session=session, only_mask=True)
    if not isinstance(mask, Image.Image):
        raise TypeError(f"{model_name} did not return a Pillow mask image.")
    mask = mask.convert("L")
    if mask.size != source.size:
        raise ValueError(f"{model_name} mask size {mask.size} does not match source {source.size}.")

    histogram = mask.histogram()
    pixel_count = mask.width * mask.height
    transparent_fraction = histogram[0] / pixel_count
    visible_fraction = (pixel_count - histogram[0]) / pixel_count
    if transparent_fraction < MIN_COVERAGE or visible_fraction < MIN_COVERAGE:
        raise ValueError(
            f"{model_name} returned an empty or full-frame mask; inspect the source and rerun. "
            "This is not a valid foreground cutout."
        )

    bbox = mask.getbbox()
    opaque_fraction = histogram[255] / pixel_count
    soft_alpha_fraction = sum(histogram[1:255]) / pixel_count
    bbox_fraction = (
        ((bbox[2] - bbox[0]) * (bbox[3] - bbox[1])) / pixel_count
        if bbox else 0.0
    )
    touches_image_edge = bool(
        bbox and (bbox[0] == 0 or bbox[1] == 0
                  or bbox[2] == source.width or bbox[3] == source.height)
    )
    diagnostic_warnings = []
    if visible_fraction < 0.005:
        diagnostic_warnings.append("very_small_foreground_area")
    if visible_fraction > 0.90:
        diagnostic_warnings.append("foreground_covers_over_90_percent")
    if touches_image_edge:
        diagnostic_warnings.append("mask_touches_source_image_edge")
    if soft_alpha_fraction > 0.20:
        diagnostic_warnings.append("large_fraction_of_mask_has_partial_alpha")
    if opaque_fraction < 0.001:
        diagnostic_warnings.append("almost_no_fully_opaque_pixels")

    cutout = source.convert("RGBA")
    cutout.putalpha(mask)

    mask_path = output_dir / f"{object_id}-mask.png"
    cutout_path = output_dir / f"{object_id}-cutout.png"
    preview_path = output_dir / f"{object_id}-checkerboard-preview.jpg"
    mask.save(mask_path)
    cutout.save(cutout_path)
    make_preview(source, cutout, preview_path)

    model_files: list[dict[str, str]] = []
    if model_dir and model_dir.is_dir():
        for path in sorted(model_dir.glob("*.onnx")):
            model_files.append({"file": path.name, "sha256": sha256(path)})
    metadata = {
        "schema_version": "1.0.0",
        "status": "generated_pending_human_review_not_production_approved",
        "object_id": object_id,
        "source_image": str(input_path),
        "source_sha256": sha256(input_path),
        "source_dimensions": {"width": source.width, "height": source.height},
        "model": model_name,
        "model_variant": ("sam_vit_b_01ec64_quantized" if model_name == "sam" else "isnet-general-use"),
        "segmentation_semantics": ("prompted_single_object_candidate" if model_name == "sam" else "automatic_foreground_baseline"),
        "model_package": "rembg",
        "model_package_version": _package_version(),
        "model_license_reference": MODEL_LICENSE_URL,
        "wrapper_license": "MIT",
        "wrapper_license_reference": WRAPPER_LICENSE_URL,
        "model_files": model_files,
        "prompts": prompts,
        "mask": {"file": mask_path.name, "sha256": sha256(mask_path),
                 "transparent_fraction": transparent_fraction,
                 "visible_fraction": visible_fraction,
                 "opaque_fraction": opaque_fraction,
                 "soft_alpha_fraction": soft_alpha_fraction,
                 "foreground_bbox_pixels": list(bbox) if bbox else None,
                 "foreground_bbox_fraction_of_frame": bbox_fraction,
                 "touches_source_image_edge": touches_image_edge,
                 "diagnostic_warnings": diagnostic_warnings},
        "cutout": {"file": cutout_path.name, "sha256": sha256(cutout_path)},
        "preview": {"file": preview_path.name, "sha256": sha256(preview_path)},
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "commercial_use": False,
        "rights_reviewed": False,
        "background_reconstructed": False,
        "consumed_by_renderer": False,
        "human_visual_review": "pending",
        "notice": (
            "This is one SAM mask candidate for one prompted object. It is not an approved "
            "layer, does not reconstruct hidden background pixels, and must be inspected at "
            "full resolution and phone size. A separate prompt/run is required for each object."
        ),
    }
    manifest_path = output_dir / f"{object_id}-segmentation-review.json"
    manifest_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return metadata


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--prompts", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--model-dir", type=Path, default=Path.home() / ".rembg/models")
    parser.add_argument("--model", choices=("sam", "isnet-general-use"), default="sam")
    args = parser.parse_args()
    if not args.input.is_file() or not args.prompts.is_file():
        parser.error("Input image and prompt JSON must both exist.")
    try:
        result = process_image(args.input, args.prompts, args.output, model_dir=args.model_dir, model_name=args.model)
    except Exception as exc:
        print(f"SEGMENTATION EXPERIMENT FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({
        "status": result["status"],
        "object_id": result["object_id"],
        "mask": result["mask"],
        "cutout": result["cutout"],
        "preview": result["preview"],
        "commercial_use": False,
        "background_reconstructed": False,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
