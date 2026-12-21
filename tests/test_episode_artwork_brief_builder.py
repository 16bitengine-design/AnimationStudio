import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "build_episode_artwork_briefs",
    Path(__file__).parents[1] / "scripts" / "build_episode_artwork_briefs.py",
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

EPISODE_DIR = Path(__file__).parents[1] / "episodes" / "living-blueprint" / "the-umbrella-house-rescue-01"


def test_umbrella_episode_builds_ten_ordered_briefs_with_channel_identity():
    import json
    story = json.loads((EPISODE_DIR / "story.json").read_text(encoding="utf-8"))
    briefs = MOD.build(story)

    assert briefs["status"] == "briefs_only_not_generated_not_approved"
    assert briefs["episode_id"] == "the-umbrella-house-rescue-01"
    assert briefs["channel_id"] == "living-blueprint"
    assert len(briefs["shots"]) == 10
    assert [shot["shot_id"] for shot in briefs["shots"]] == [f"{i:02d}" for i in range(1, 11)]
    assert all(shot["episode_id"] == briefs["episode_id"] for shot in briefs["shots"])
    assert all(shot["channel"] == briefs["channel_id"] for shot in briefs["shots"])
    assert all(shot["artwork_direction"].strip() for shot in briefs["shots"])


def test_brief_builder_rejects_nonsequential_shots():
    import json
    import pytest
    story = json.loads((EPISODE_DIR / "story.json").read_text(encoding="utf-8"))
    story["shots"][1]["shot_id"] = "shot-03"

    with pytest.raises(ValueError, match="sequential"):
        MOD.build(story)


def test_brief_builder_rejects_missing_episode_identity():
    import json
    import pytest
    story = json.loads((EPISODE_DIR / "story.json").read_text(encoding="utf-8"))
    story["channel_id"] = ""

    with pytest.raises(ValueError, match="ID, channel ID"):
        MOD.build(story)
