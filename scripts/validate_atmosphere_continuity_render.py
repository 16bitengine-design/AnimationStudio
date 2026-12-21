#!/usr/bin/env python3
"""Pixel-check that a moving rain layer remains visible and continuous across cuts."""
from __future__ import annotations
import argparse
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageChops

def extract(video: Path, time: float, target: Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-ss", str(time), "-i", str(video),
                    "-frames:v", "1", "-y", str(target)], check=True)

def rain_mask(path: Path) -> Image.Image:
    with Image.open(path) as source:
        red, green, blue = source.convert("RGB").split()
        r = red.point(lambda value: 255 if value > 220 else 0)
        g = green.point(lambda value: 255 if value > 225 else 0)
        b = blue.point(lambda value: 255 if value > 230 else 0)
        mask = ImageChops.logical_and(ImageChops.logical_and(r.convert("1"), g.convert("1")), b.convert("1"))
        count = sum(mask.histogram()[1:])
        if count < 500:
            raise ValueError(f"continuous rain is missing or too sparse in {path}: {count} bright pixels")
        return mask

def best_downward_shift(before: Image.Image, after: Image.Image) -> tuple[int, float]:
    width, height = before.size
    best_shift, best_score = 0, -1.0
    for shift in range(0, 16):
        a = before.crop((0, 0, width, height - shift))
        b = after.crop((0, shift, width, height))
        intersection = sum(ImageChops.logical_and(a, b).histogram()[1:])
        union = sum(ImageChops.logical_or(a, b).histogram()[1:])
        score = intersection / union if union else 0.0
        if score > best_score:
            best_shift, best_score = shift, score
    return best_shift, best_score

def validate(video: Path) -> list[str]:
    if not video.is_file() or video.stat().st_size == 0:
        return [f"missing or empty atmosphere regression MP4: {video}"]
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        samples = [root / f"frame-{i}.png" for i in range(4)]
        for path, timestamp in zip(samples, (4.8, 5.2, 9.8, 10.2)):
            extract(video, timestamp, path)
        try:
            masks = [rain_mask(path) for path in samples]
        except ValueError as exc:
            return [str(exc)]
    for index, cut_time in ((0, 5), (2, 10)):
        shift, similarity = best_downward_shift(masks[index], masks[index + 1])
        if not 3 <= shift <= 12:
            return [f"rain motion was not continuous across cut near {cut_time}s: best matched downward shift {shift}px (similarity {similarity:.3f})"]
        if similarity < 0.20:
            return [f"rain pattern did not remain recognisable across cut near {cut_time}s: overlap score {similarity:.3f}"]
    return []

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path)
    args = parser.parse_args()
    errors = validate(args.video)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: rain remains visible and its rendered streak pattern moves continuously across both hard cuts.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
