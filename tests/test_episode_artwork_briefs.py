import importlib.util
import json
from pathlib import Path

SPEC=importlib.util.spec_from_file_location("build_episode_artwork_briefs", Path(__file__).parents[1]/"scripts/build_episode_artwork_briefs.py")
MOD=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(MOD)

def test_umbrella_episode_briefs_are_episode_scoped_and_complete():
    root=Path(__file__).parents[1]
    story=json.loads((root/"episodes/living-blueprint/the-umbrella-house-rescue-01/story.json").read_text())
    data=MOD.build(story)
    assert data["episode_id"]=="the-umbrella-house-rescue-01"
    assert len(data["shots"])==10
    assert all(x["episode_id"]==data["episode_id"] for x in data["shots"])
    assert [x["shot_id"] for x in data["shots"]]==[f"{i:02d}" for i in range(1,11)]
    assert "rain" in data["shots"][0]["artwork_direction"].lower()
    assert "kitten" in data["shots"][-1]["artwork_direction"].lower()

def test_builder_rejects_wrong_shot_count():
    story={"episode_id":"x","channel_id":"living-blueprint","shots":[]}
    try: MOD.build(story)
    except ValueError: return
    assert False, "invalid episode accepted"
