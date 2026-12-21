import json
import tempfile
import unittest
from pathlib import Path

from scripts.compare_episode_history import compare, load_history


def story(episode_id, channel, logline, beat, shot):
    return {
        "episode_id": episode_id,
        "channel_id": channel,
        "logline": logline,
        "beats": [{"name": "custom", "visual_action": beat}],
        "shots": [{"visual_action": shot, "camera": "close view", "transition": "cut"}],
        "causal_chains": [{"cause": "A causes B", "effect": "B follows A"}],
        "visual_bible": {"environment": "rainy market street"},
    }


class EpisodeHistoryComparisonTests(unittest.TestCase):
    def test_compares_same_and_cross_channel_history(self):
        candidate = story("new-episode", "consequence-engine", "A silver key unlocks a hidden greenhouse.", "The key turns inside an old lock.", "A hidden greenhouse door opens.")
        history = [
            story("old-same", "consequence-engine", "A silver key unlocks a hidden greenhouse.", "The key turns inside an old lock.", "A hidden greenhouse door opens."),
            story("old-other", "living-blueprint", "A tower grows around a sleeping tree.", "Branches lift stone floors.", "A tower rises around roots."),
        ]
        report = compare(candidate, history)
        self.assertEqual(report["history_count_compared"], 2)
        self.assertEqual(report["same_channel_comparisons"], 1)
        self.assertEqual(report["cross_channel_comparisons"], 1)
        self.assertEqual(report["comparisons"][0]["episode_id"], "old-same")
        self.assertTrue(report["comparisons"][0]["human_review_required"])

    def test_history_loader_includes_all_five_pilot_concepts(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "episodes"
            production = Path(temporary) / "production"
            root.mkdir()
            production.mkdir()
            pilot_data = {"pilots": [
                {"channel": f"channel-{i}", "title": f"Pilot {i}", "story_logic": f"Story {i}",
                 "visual_identity": f"Visual identity {i}", "shots": [["01", "0-5", f"Action {i}", f"Purpose {i}"]]}
                for i in range(5)
            ]}
            (production / "inspection-pilot-storyboards.json").write_text(json.dumps(pilot_data), encoding="utf-8")
            history = load_history(root)
            self.assertEqual(len(history), 5)
            self.assertTrue(all(item["episode_id"].startswith("inspection-pilot-") for item in history))

    def test_excludes_candidate_itself(self):
        candidate = story("same-id", "consequence-engine", "A unique story premise.", "One action changes the world.", "A new visual event unfolds.")
        candidate["_source_path"] = "/archive/same-id/story.json"
        report = compare(candidate, [candidate])
        self.assertEqual(report["history_count_compared"], 0)

    def test_low_lexical_overlap_is_not_claimed_as_proof(self):
        candidate = story("new", "feelings-have-physics", "A glass orchard blooms beneath moonlight.", "Crystal leaves tremble.", "A silver branch bends.")
        previous = story("old", "living-blueprint", "A clockwork whale crosses a desert.", "Gears turn beneath sand.", "A brass fin rises.")
        candidate["shots"][0].update({"camera": "extreme macro orbit", "transition": "light leak dissolve"})
        previous["shots"][0].update({"camera": "distant aerial sweep", "transition": "hard match cut"})
        candidate["causal_chains"] = [{"cause": "moonlight freezes petals", "effect": "glass branches ring"}]
        previous["causal_chains"] = [{"cause": "pressure turns gears", "effect": "metal fins rotate"}]
        candidate["visual_bible"] = {"environment": "crystalline orchard beneath violet stars"}
        previous["visual_bible"] = {"environment": "vast copper desert beneath red clouds"}
        report = compare(candidate, [previous])
        self.assertIn("lexical", report["limitation"])
        self.assertEqual(report["automated_decision"], "no_high_lexical_overlap_detected")


if __name__ == "__main__":
    unittest.main()
