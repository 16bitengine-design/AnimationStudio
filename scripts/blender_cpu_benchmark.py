#!/usr/bin/env python3
"""Bounded Blender CPU capability benchmark; never creates production episode assets."""
from __future__ import annotations

import argparse
import json
import time
import sys
from pathlib import Path

import bpy


def build_scene():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.render.resolution_x = 480
    scene.render.resolution_y = 854
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 24
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    scene.world.color = (0.055, 0.07, 0.10)

    # Neutral benchmark geometry only. It is deliberately not episode artwork.
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, -1.1))
    ground = bpy.context.object
    ground.name = "benchmark_ground"

    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.8, location=(0, 0, 0))
    hero = bpy.context.object
    hero.name = "benchmark_subject"
    hero.scale = (0.72, 0.72, 1.0)
    hero.keyframe_insert(data_path="location", frame=1)
    hero.location.x = 0.8
    hero.keyframe_insert(data_path="location", frame=24)

    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.08, location=(0, 0, 1.25))
    accent = bpy.context.object
    accent.name = "benchmark_detail"
    accent.keyframe_insert(data_path="rotation_euler", frame=1)
    accent.rotation_euler.z = 1.2
    accent.keyframe_insert(data_path="rotation_euler", frame=24)

    for name, location, energy, size in [
        ("key", (3, -4, 5), 900, 4),
        ("fill", (-4, -1, 2), 500, 3),
        ("rim", (0, 4, 3), 1100, 2),
    ]:
        bpy.ops.object.light_add(type="AREA", location=location)
        light = bpy.context.object
        light.name = name
        light.data.energy = energy
        light.data.shape = "DISK"
        light.data.size = size
        direction = -light.location
        light.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    bpy.ops.object.camera_add(location=(4.2, -7.5, 3.1))
    camera = bpy.context.object
    camera.rotation_euler = (1.18, 0, 0.48)
    scene.camera = camera
    camera.data.lens = 48
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = "//blender-cpu-benchmark"
    scene.camera.data.dof.use_dof = False
    return scene


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    args = parser.parse_args(argv)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    scene = build_scene()
    scene.render.filepath = str((args.output_dir / "benchmark").resolve())
    started = time.monotonic()
    bpy.ops.render.render(animation=True)
    elapsed = time.monotonic() - started
    video = args.output_dir / "benchmark0001-0024.mp4"
    # Blender's FFmpeg output naming may vary by build; discover the single MP4.
    videos = list(args.output_dir.glob("*.mp4"))
    if len(videos) != 1:
        raise RuntimeError(f"Expected exactly one benchmark MP4, found {len(videos)}.")
    video = videos[0]
    report = {
        "benchmark_id": "animationstudio-blender-cpu-24-frame",
        "purpose": "bounded_renderer_feasibility_only_not_episode_artwork",
        "blender_version": bpy.app.version_string,
        "engine": scene.render.engine,
        "device": "CPU",
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "fps": scene.render.fps,
        "frames": scene.frame_end - scene.frame_start + 1,
        "samples": scene.cycles.samples,
        "elapsed_seconds": round(elapsed, 3),
        "seconds_per_frame": round(elapsed / (scene.frame_end - scene.frame_start + 1), 3),
        "estimated_50_second_episode_seconds_at_linear_rate": round(
            elapsed / (scene.frame_end - scene.frame_start + 1) * 24 * 50, 1
        ),
        "video_bytes": video.stat().st_size,
        "production_artwork": False,
        "production_approval": False,
    }
    (args.output_dir / "benchmark-report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
