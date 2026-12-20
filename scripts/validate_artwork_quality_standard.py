#!/usr/bin/env python3
"""Validate the mandatory shared artwork quality standard."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STANDARD = ROOT / "production" / "artwork-quality-standard.json"

def validate(data):
    errors = []
    if data.get("status") != "mandatory_for_all_channels":
        errors.append("artwork standard must be mandatory for all channels")
    if data.get("budget_usd") != 0:
        errors.append("artwork standard must preserve the zero-dollar budget")
    dimensions = data.get("delivery_format", {}).get("minimum_final_pixels", {})
    if dimensions != {"width": 1080, "height": 1920}:
        errors.append("minimum final dimensions must be 1080x1920")
    if len(data.get("creative_rules", [])) < 10:
        errors.append("at least ten shared creative rules are required")
    channels = data.get("channel_rules", {})
    expected = {"consequence-engine", "feelings-have-physics", "civilizations-of-the-impossible", "living-blueprint", "the-unseen-connection"}
    if set(channels) != expected:
        errors.append("channel-specific artwork rules must cover exactly all five channels")
    review = data.get("human_review", {})
    if review.get("minimum_each_score") != 4 or review.get("reviewer_approval_required") is not True:
        errors.append("human review must require at least 4/5 on every criterion")
    if review.get("rights_approval_is_separate") is not True:
        errors.append("rights approval must remain a separate gate")
    if len(review.get("criteria", [])) < 7:
        errors.append("at least seven human-review criteria are required")
    if data.get("release_gate", "").find("rights review") < 0:
        errors.append("release gate must include rights review")
    return errors

def main():
    data = json.loads(STANDARD.read_text(encoding="utf-8"))
    errors = validate(data)
    if errors:
        raise SystemExit("\\n".join(errors))
    print("Artwork quality standard validated: shared rules, five channel bibles and 4/5 human gate.")

if __name__ == "__main__":
    main()
