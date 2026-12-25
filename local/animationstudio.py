#!/usr/bin/env python3
"""Lightweight Windows control client for AnimationStudio cloud jobs.

This client never renders locally. It submits jobs to a configured cloud worker,
checks job status, and downloads finished ZIP deliverables.
Python 3.10+, standard library only.
"""
from __future__ import annotations
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

DEFAULT_CONFIG = Path.home() / ".animationstudio" / "config.json"

class StudioError(RuntimeError):
    pass

def load_config(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise StudioError(
            f"Configuration not found: {path}. Copy local/config.example.json "
            "to ~/.animationstudio/config.json and configure the cloud endpoint."
        )
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StudioError(f"Cannot read configuration: {exc}") from exc
    if not isinstance(data, dict):
        raise StudioError("Configuration root must be a JSON object.")
    return data

def request_json(config: dict[str, Any], method: str, route: str,
                 payload: dict[str, Any] | None = None) -> dict[str, Any]:
    base = str(config.get("cloud_endpoint", "")).strip().rstrip("/") + "/"
    if not base.startswith("https://"):
        raise StudioError("cloud_endpoint must be a configured HTTPS URL.")
    url = urljoin(base, route.lstrip("/"))
    headers = {"Accept": "application/json", "User-Agent": "AnimationStudio-Local/0.1"}
    token = os.environ.get("ANIMATIONSTUDIO_API_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = None
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=int(config.get("request_timeout_seconds", 30))) as response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read(4096).decode("utf-8", "replace")
        raise StudioError(f"Cloud service returned HTTP {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise StudioError(f"Could not reach cloud service: {exc}") from exc
    try:
        result = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise StudioError("Cloud service returned invalid JSON.") from exc
    if not isinstance(result, dict):
        raise StudioError("Cloud service response must be a JSON object.")
    return result

def make_job_payload(args: argparse.Namespace) -> dict[str, Any]:
    parameters = json.loads(args.parameters) if args.parameters else {}
    if not isinstance(parameters, dict):
        raise StudioError("--parameters must contain a JSON object.")
    return {
        "task": args.task,
        "channel": args.channel,
        "parameters": parameters,
        "budget_usd": 0,
        "allow_paid_usage": False,
        "request_source": "local-windows-controller"
    }

def ensure_execution_allowed(config: dict[str, Any]) -> None:
    if not config.get("execution_enabled", False):
        raise StudioError("Cloud execution is disabled. Enable only after provider, free quota, storage, egress and worker health are verified.")
    if config.get("allow_paid_usage", False):
        raise StudioError("The project is $0-only; paid usage must remain disabled.")

def command_doctor(config: dict[str, Any]) -> int:
    print("Local controller: available")
    print(f"Python: {sys.version.split()[0]}")
    print(f"Cloud endpoint configured: {'yes' if config.get('cloud_endpoint') else 'no'}")
    print("Local rendering: disabled")
    print("Paid usage: disabled")
    if not config.get("cloud_endpoint"):
        print("Cloud connectivity: not tested (endpoint is not configured)")
        return 2
    health = request_json(config, "GET", "/v1/health")
    print(f"Cloud service: {health.get('status', 'unknown')}")
    print(f"Worker readiness: {health.get('worker_ready', 'unknown')}")
    return 0 if health.get("status") == "ok" else 2

def command_submit(config: dict[str, Any], args: argparse.Namespace) -> int:
    ensure_execution_allowed(config)
    result = request_json(config, "POST", "/v1/jobs", make_job_payload(args))
    job_id = result.get("job_id")
    if not job_id:
        raise StudioError("Cloud service did not return a job_id.")
    print(f"Submitted job: {job_id}")
    print(f"State: {result.get('state', 'unknown')}")
    return 0

def command_status(config: dict[str, Any], job_id: str) -> int:
    result = request_json(config, "GET", f"/v1/jobs/{job_id}")
    print(json.dumps(result, indent=2))
    return 0

def command_download(config: dict[str, Any], job_id: str) -> int:
    result = request_json(config, "GET", f"/v1/jobs/{job_id}/artifact")
    artifact_url = result.get("download_url")
    if not artifact_url or not str(artifact_url).startswith("https://"):
        raise StudioError("No verified HTTPS ZIP download_url is available for this job.")
    output_dir = Path(config.get("download_directory", str(Path.home() / "AnimationStudio_Deliveries"))).expanduser()
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / f"AnimationStudio_{job_id}.zip"
    req = urllib.request.Request(artifact_url, headers={"User-Agent": "AnimationStudio-Local/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=int(config.get("download_timeout_seconds", 300))) as response:
            with target.open("wb") as stream:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    stream.write(chunk)
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        target.unlink(missing_ok=True)
        raise StudioError(f"Download failed: {exc}") from exc
    try:
        with zipfile.ZipFile(target) as archive:
            bad = archive.testzip()
            if bad:
                raise StudioError(f"ZIP integrity check failed at {bad}.")
    except (zipfile.BadZipFile, OSError) as exc:
        target.unlink(missing_ok=True)
        raise StudioError(f"Downloaded artifact is not a valid ZIP: {exc}") from exc
    print(f"Verified ZIP saved to: {target}")
    return 0

def command_run(config: dict[str, Any], args: argparse.Namespace) -> int:
    """Submit, monitor and download a cloud job from one local command."""
    ensure_execution_allowed(config)
    result = request_json(config, "POST", "/v1/jobs", make_job_payload(args))
    job_id = result.get("job_id")
    if not job_id:
        raise StudioError("Cloud service did not return a job_id.")
    print(f"Cloud job: {job_id}")
    interval = max(5, int(config.get("poll_interval_seconds", 30)))
    timeout = max(interval, int(config.get("job_timeout_seconds", 43200)))
    deadline = time.monotonic() + timeout
    while True:
        status = request_json(config, "GET", f"/v1/jobs/{job_id}")
        state = str(status.get("state", "unknown")).lower()
        progress = status.get("progress")
        stage = status.get("stage")
        print(f"Job {job_id}: {state}" + (f" | {stage}" if stage else "") + (f" | {progress}%" if progress is not None else ""))
        if state == "completed":
            return command_download(config, job_id)
        if state in {"failed", "blocked", "cancelled"}:
            raise StudioError(f"Cloud job {job_id} ended in state '{state}'. Check it with the status command.")
        if time.monotonic() >= deadline:
            raise StudioError(f"Monitoring timed out. Cloud job {job_id} may still be running; check it later with the status command.")
        time.sleep(interval)

def add_job_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--task", required=True, choices=["environment-build", "character-build", "episode-production"])
    parser.add_argument("--channel", required=True, choices=[
        "consequence-engine", "feelings-have-physics", "civilizations-of-the-impossible",
        "living-blueprint", "the-unseen-connection", "all"
    ])
    parser.add_argument("--parameters", help="Optional JSON object of task parameters")

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="animationstudio", description="Local control for cloud-based AnimationStudio production.")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Check local setup and cloud worker health")
    submit = sub.add_parser("submit", help="Submit a cloud job without monitoring it")
    add_job_arguments(submit)
    run = sub.add_parser("run", help="Submit, monitor and download a cloud job")
    add_job_arguments(run)
    status = sub.add_parser("status", help="Check a cloud job")
    status.add_argument("job_id")
    download = sub.add_parser("download", help="Download and verify a finished ZIP")
    download.add_argument("job_id")
    return parser

def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        config = load_config(args.config)
        if args.command == "doctor":
            return command_doctor(config)
        if args.command == "submit":
            return command_submit(config, args)
        if args.command == "run":
            return command_run(config, args)
        if args.command == "status":
            return command_status(config, args.job_id)
        if args.command == "download":
            return command_download(config, args.job_id)
        parser.error("Unknown command")
    except (StudioError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
