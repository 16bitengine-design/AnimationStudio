#!/usr/bin/env python3
"""Discover and validate every real scene-layer manifest in the repository.

The template is deliberately excluded. An empty discovery is reported as a
blocked production state, not treated as evidence that any shot is ready.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from .validate_scene_layers import validate
except ImportError:  # Direct execution as a GitHub Actions script.
    from validate_scene_layers import validate


def discover(root: Path) -> list[Path]:
    return sorted(
        path for path in root.rglob("scene-layer-manifest.json")
        if ".git" not in path.parts and path.is_file()
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    manifests = discover(args.root)
    if not manifests:
        print(
            "BLOCKED: no production scene-layer manifests discovered; "
            "no layered shots can be considered ready."
        )
        return 0

    failed = False
    for manifest in manifests:
        errors = validate(manifest)
        if errors:
            failed = True
            print(f"FAILED: {manifest}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"PASSED: {manifest}")
    if failed:
        print("Scene-layer validation failed; production rendering must remain blocked.", file=sys.stderr)
        return 1
    print(f"Validated {len(manifests)} scene-layer manifest(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
