import json
import unittest
from pathlib import Path


class SchemaJsonTests(unittest.TestCase):
    def test_topic_schema_is_valid_json(self):
        schema_path = Path(__file__).resolve().parents[1] / "schemas" / "topic.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(schema["properties"]["duplicate_check_scope"]["const"], "all_five_channels")


if __name__ == "__main__":
    unittest.main()
