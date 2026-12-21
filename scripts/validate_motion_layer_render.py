#!/usr/bin/env python3
"""Verify that MotionLayer produces real object displacement in rendered pixels."""
from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image


def magenta_bounds(image_path: Path) -> tuple[int, int, int, int]:
    with Image.open(image_path).convert("RGB") as image:
        pixels = image.load()
        xs: list[int] = []
        ys: list[int] = []
        for y in range(image.height):
            for x in range(image.width):
                red, green, blue = pixels[x, y]
                if red > 220 and blue > 220 and green < 40:
                    xs.append(x)
                    ys.append(y)
        if not xs:
            raise ValueError(f"magenta test object missing from {image_path}")
        return min(xs), min(ys), max(xs), max(ys)


def extract_frame(video: Path, timestamp: float, destination: Path) -> None:
    subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(timestamp), "-i", str(video),
         "-frames:v", "1", "-y", str(destination)],
        check=True,
    )


def validate(video: Path) -> list[str]:
    if not video.is_file() or video.stat().st_size == 0:
        return [f"missing or empty regression MP4: {video}"]
    with tempfile.TemporaryDirectory() as temp:
        first = Path(temp) / "first.png"
        middle = Path(temp) / "middle.png"
        last = Path(temp) / "last.png"
        try:
            extract_frame(video, 0.2, first)
            extract_frame(video, 1.4, middle)
            extract_frame(video, 2.7, last)
            a, b, c = map(magenta_bounds, (first, middle, last))
        except (subprocess.CalledProcessError, ValueError) as exc:
            return [str(exc)]

    center = lambda box: (box[0] + box[2]) / 2
    if abs(center(a) - center(b)) < 150:
        return [f"object did not move far enough between early and middle frames: {a}, {b}"]
    if abs(center(a) - center(c)) > 45:
        return [f"object did not return near its starting position: {a}, {c}"]
    width = lambda box: box[2] - box[0] + 1
    height = lambda box: box[3] - box[1] + 1
    if not (85 <= width(a) <= 115 and 85 <= height(a) <= 115):
        return [f"unexpected object dimensions; expected about 100x100 pixels, got {a}"]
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
    print("PASS: rendered object visibly moves and returns; pixel bounds verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
