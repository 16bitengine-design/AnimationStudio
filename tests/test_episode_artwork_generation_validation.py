import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "generate_inspection_pilot_artwork",
    Path(__file__).parents[1] / "scripts/generate_inspection_pilot_artwork.py",
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def sample_briefs():
    return {"shots": [
        {"episode_id": "umbrella-01", "channel": "living-blueprint",
         "shot_id": f"{i:02d}", "artwork_direction": f"Clear physical action {i}"}
        for i in range(1, 11)
    ]}


def test_validate_briefs_accepts_episode_scoped_shots():
    shots = MOD.validate_briefs(sample_briefs(), "living-blueprint", "umbrella-01")
    assert len(shots) == 10


def test_validate_briefs_rejects_wrong_episode_or_channel():
    import pytest
    with pytest.raises(ValueError, match="No briefs found"):
        MOD.validate_briefs(sample_briefs(), "living-blueprint", "wrong-episode")
    with pytest.raises(ValueError, match="No briefs found"):
        MOD.validate_briefs(sample_briefs(), "consequence-engine", "umbrella-01")


def test_validate_briefs_rejects_duplicate_shot_identity():
    import pytest
    data = sample_briefs()
    data["shots"][1]["shot_id"] = "01"
    with pytest.raises(ValueError, match="duplicate"):
        MOD.validate_briefs(data, "living-blueprint", "umbrella-01")


def test_validate_briefs_rejects_empty_prompt():
    import pytest
    data = sample_briefs()
    data["shots"][0]["artwork_direction"] = " "
    with pytest.raises(ValueError, match="non-empty"):
        MOD.validate_briefs(data, "living-blueprint", "umbrella-01")


def test_write_manifest_is_atomic_and_valid_json(tmp_path):
    manifest_path = tmp_path / "review-manifest.json"
    payload = {"status": "pending_review", "assets": [{"shot_id": "01"}]}

    MOD.write_manifest(manifest_path, payload)

    import json
    assert json.loads(manifest_path.read_text(encoding="utf-8")) == payload
    assert not manifest_path.with_suffix(".json.tmp").exists()



def test_reference_files_does_not_duplicate_first_shot_as_previous_reference(tmp_path, monkeypatch):
    anchor = tmp_path / "shot-01.jpg"
    anchor.write_bytes(b"same-image")
    calls = []
    monkeypatch.setattr(MOD, "reference_bytes", lambda path: calls.append(path) or path.name.encode())

    files = MOD.reference_files(anchor, anchor)

    assert files == {"input_image_0": b"shot-01.jpg"}
    assert calls == [anchor]


def test_reference_files_uses_episode_anchor_and_distinct_previous_shot(tmp_path, monkeypatch):
    anchor = tmp_path / "shot-01.jpg"
    previous = tmp_path / "shot-02.jpg"
    anchor.write_bytes(b"anchor")
    previous.write_bytes(b"previous")
    calls = []
    monkeypatch.setattr(MOD, "reference_bytes", lambda path: calls.append(path) or path.name.encode())

    files = MOD.reference_files(anchor, previous)

    assert files == {
        "input_image_0": b"shot-01.jpg",
        "input_image_1": b"shot-02.jpg",
    }
    assert calls == [anchor, previous]
