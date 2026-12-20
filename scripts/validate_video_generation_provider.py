#!/usr/bin/env python3
"""Fail-closed validation for the image-to-video provider decision."""
import json
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "production" / "video-generation-provider.json"


def validate(config):
    errors = []
    if config.get("budget_usd") != 0:
        errors.append("video generation budget must remain exactly $0")
    if config.get("publishing") != "disabled":
        errors.append("publishing must remain disabled")
    if config.get("fail_closed") is not True:
        errors.append("provider gate must fail closed")
    if config.get("no_paid_fallback") is not True:
        errors.append("paid fallback must remain prohibited")
    if config.get("no_account_rotation") is not True:
        errors.append("account rotation must remain prohibited")

    candidates = config.get("evaluated_candidates", [])
    candidate_ids = [item.get("id") for item in candidates if isinstance(item, dict)]
    if len(candidate_ids) != len(set(candidate_ids)):
        errors.append("evaluated provider candidate IDs must be unique")

    selected = config.get("provider")
    enabled = config.get("generation_enabled")
    if selected is None:
        if enabled is not False:
            errors.append("generation cannot be enabled without a selected provider")
        if config.get("status") != "blocked_no_provider_meets_required_free_throughput":
            errors.append("a null provider must retain the blocked status")
        if any(item.get("production_approved") is True for item in candidates if isinstance(item, dict)):
            errors.append("an unselected candidate cannot be marked production-approved")
    else:
        if not isinstance(selected, dict) or not selected.get("id"):
            errors.append("selected provider must be an object with an ID")
        else:
            matches = [item for item in candidates if isinstance(item, dict) and item.get("id") == selected["id"]]
            if len(matches) != 1 or matches[0].get("production_approved") is not True:
                errors.append("selected provider must match exactly one production-approved candidate")
            if enabled is not True:
                errors.append("selected production-approved provider requires generation_enabled=true")
    return errors


def main():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    errors = validate(config)
    if errors:
        raise SystemExit("\\n".join(errors))
    print("Video-generation provider gate is valid; current provider decision remains fail-closed.")


if __name__ == "__main__":
    main()
