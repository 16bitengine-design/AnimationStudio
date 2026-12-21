#!/usr/bin/env python3
"""Pixel-check that a moving rain layer remains visible and continuous across cuts."""
from __future__ import annotations
import argparse
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

def extract(video: Path, time: float, target: Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-ss", str(time), "-i", str(video),
                    "-frames:v", "1", "-y", str(target)], check=True)

def rain_stats(path: Path) -> tuple[int, float]:
    with Image.open(path) as source:
        image = source.convert("RGB")
        pixels = image.load()
        count = 0
        total_y = 0
        for y in range(image.height):
            for x in range(image.width):
                r, g, b = pixels[x, y]
                if r > 220 and g > 225 and b > 230:
                    count += 1
                    total_y += y
        if count < 500:
            raise ValueError(f"continuous rain is missing or too sparse in {path}: {count} bright pixels")
        return count, total_y / count

def validate(video: Path) -> list[str]:
    if not video.is_file() or video.stat().st_size == 0:
        return [f"missing or empty atmosphere regression MP4: {video}"]
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        samples = [root / f"frame-{i}.png" for i in range(4)]
        for path, timestamp in zip(samples, (4.8, 5.2, 9.8, 10.2)):
            extract(video, timestamp, path)
        try:
            stats = [rain_stats(path) for path in samples]
        except ValueError as exc:
            return [str(exc)]
    for index in (0, 2):
        before, after = stats[index], stats[index + 1]
        shift = after[1] - before[1]
        if not 3 <= shift <= 12:
            return [f"rain motion was not continuous across cut near {5 if index == 0 else 10}s: centroid shift {shift:.2f}px"]
        ratio = after[0] / before[0]
        if not 0.65 <= ratio <= 1.35:
            return [f"rain visibility changed abruptly across cut: pixel-count ratio {ratio:.2f}"]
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
    print("PASS: rain remains visible and its rendered-pixel motion continues across both hard cuts.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
