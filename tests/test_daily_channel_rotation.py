import importlib.util
import unittest
from datetime import date

MODULE_PATH = __import__("pathlib").Path(__file__).resolve().parents[1] / "scripts" / "select_daily_channels.py"
SPEC = importlib.util.spec_from_file_location("select_daily_channels", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class DailyChannelRotationTests(unittest.TestCase):
    def test_monday_to_friday_rotation_matches_three_per_day_plan(self):
        expected = [
            ["consequence-engine", "feelings-have-physics", "civilizations-of-the-impossible"],
            ["living-blueprint", "the-unseen-connection", "consequence-engine"],
            ["feelings-have-physics", "civilizations-of-the-impossible", "living-blueprint"],
            ["the-unseen-connection", "consequence-engine", "feelings-have-physics"],
            ["civilizations-of-the-impossible", "living-blueprint", "the-unseen-connection"],
        ]
        for offset, channels in enumerate(expected):
            self.assertEqual(MODULE.channels_for_day(date(2026, 12, 21) + __import__("datetime").timedelta(days=offset)), channels)

    def test_every_channel_appears_three_times_in_five_days(self):
        counts = {channel: 0 for channel in MODULE.CHANNELS}
        for offset in range(5):
            for channel in MODULE.channels_for_day(date(2026, 12, 21) + __import__("datetime").timedelta(days=offset)):
                counts[channel] += 1
        self.assertEqual(set(counts.values()), {3})

    def test_each_day_has_three_distinct_channels(self):
        for offset in range(10):
            selected = MODULE.channels_for_day(date(2026, 12, 21) + __import__("datetime").timedelta(days=offset))
            self.assertEqual(len(selected), 3)
            self.assertEqual(len(set(selected)), 3)


if __name__ == "__main__":
    unittest.main()
