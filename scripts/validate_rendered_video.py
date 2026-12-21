#!/usr/bin/env python3
"""Assert the technical contract of a rendered Remotion MP4 using ffprobe."""
from __future__ import annotations

import argparse
import json
import subprocess
from fractions import Fraction
from pathlib import Path


def probe(path: Path) -> dict:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_streams", "-show_format",
            "-of", "json", str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def validate(path: Path, *, duration: float, width: int, height: int,
             fps: int, require_audio: bool) -> list[str]:
    errors: list[str] = []
    if not path.is_file() or path.stat().st_size == 0:
        return [f"missing or empty MP4: {path}"]

    try:
        data = probe(path)
    except (subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        return [f"ffprobe failed: {exc}"]

    streams = data.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    if len(video) != 1:
        return [f"expected exactly one video stream, found {len(video)}"]
    v = video[0]
    if v.get("codec_name") != "h264":
        errors.append(f"expected H.264 video, found {v.get('codec_name')}")
    if (v.get("width"), v.get("height")) != (width, height):
        errors.append(
            f"expected {width}x{height}, found {v.get('width')}x{v.get('height')}"
        )
    try:
        actual_fps = Fraction(v.get("avg_frame_rate", "0/1"))
    except (ValueError, ZeroDivisionError):
        actual_fps = Fraction(0, 1)
    if actual_fps != fps:
        errors.append(f"expected {fps} fps, found {actual_fps}")

    try:
        actual_duration = float(data.get("format", {}).get("duration", "nan"))
    except (TypeError, ValueError):
        actual_duration = float("nan")
    if not (duration - 0.1 <= actual_duration <= duration + 0.1):
        errors.append(
            f"expected duration {duration:.2f}s ±0.10s, found {actual_duration:.3f}s"
        )

    if require_audio and not audio:
        errors.append("expected an audio stream, but none was found")
    if not require_audio and audio:
        errors.append("unexpected audio stream in silent engine smoke test")
    for stream in audio:
        if stream.get("codec_name") != "aac":
            errors.append(f"expected AAC audio, found {stream.get('codec_name')}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path)
    parser.add_argument("--duration", type=float, required=True)
    parser.add_argument("--width", type=int, required=True)
    parser.add_argument("--height", type=int, required=True)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--require-audio", action="store_true")
    args = parser.parse_args()

    errors = validate(
        args.video, duration=args.duration, width=args.width,
        height=args.height, fps=args.fps, require_audio=args.require_audio,
    )
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print(
        f"PASS: {args.video} — {args.duration:g}s, "
        f"{args.width}x{args.height}, {args.fps}fps"
        + (", AAC audio" if args.require_audio else ", no audio")
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
