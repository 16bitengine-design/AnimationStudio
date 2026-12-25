import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "local" / "animationstudio.py"
SPEC = importlib.util.spec_from_file_location("animationstudio_local", MODULE_PATH)
studio = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(studio)


class LocalControllerTests(unittest.TestCase):
    def test_example_config_keeps_execution_disabled(self):
        config_path = MODULE_PATH.parent / "config.example.json"
        config = studio.load_config(config_path)
        self.assertFalse(config["execution_enabled"])
        self.assertFalse(config["allow_paid_usage"])

    def test_cloud_endpoint_requires_https(self):
        with self.assertRaises(studio.StudioError):
            studio.request_json({"cloud_endpoint": "http://example.invalid"}, "GET", "/v1/health")

    def test_submit_fails_closed_when_execution_disabled(self):
        args = type("Args", (), {
            "task": "environment-build",
            "channel": "all",
            "parameters": "{}"
        })()
        with self.assertRaises(studio.StudioError):
            studio.command_submit({
                "cloud_endpoint": "https://worker.example.invalid",
                "execution_enabled": False,
                "allow_paid_usage": False
            }, args)

    def test_non_object_parameters_are_rejected(self):
        args = type("Args", (), {
            "task": "environment-build",
            "channel": "all",
            "parameters": "[]"
        })()
        with self.assertRaises(studio.StudioError):
            studio.command_submit({
                "cloud_endpoint": "https://worker.example.invalid",
                "execution_enabled": True,
                "allow_paid_usage": False
            }, args)


if __name__ == "__main__":
    unittest.main()
