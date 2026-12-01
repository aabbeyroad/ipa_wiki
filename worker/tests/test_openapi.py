import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from worker.openapi import collect_sources, parse_response


class OpenApiCollectorTests(unittest.TestCase):
    def test_json_and_xml_normalization(self):
        self.assertEqual(parse_response(b'{"response":{"items":[{"id":1}]}}', "application/json")["response"]["items"][0]["id"], 1)
        self.assertEqual(parse_response(b'<response><item><id>1</id></item></response>', "application/xml")["item"]["id"], "1")

    @patch("worker.openapi.request_json")
    def test_mock_collection_without_real_key(self, request):
        request.return_value = {"response": {"body": {"items": {"item": [{"id": "A1", "name": "mock"}]}}}}
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "sources.json"
            config.write_text(json.dumps({"sources": [{
                "id": "mock", "title": "Mock API", "detail_url": "https://example.test/api",
                "base_url": "https://example.test/api", "operations": ["/getItems"]
            }]}), encoding="utf-8")
            items, errors = collect_sources(config, service_key="not-a-real-key", max_pages=1)
        self.assertFalse(errors)
        self.assertEqual(items[0]["source_type"], "openapi")
        self.assertIn("name: mock", items[0]["body_text"])


if __name__ == "__main__":
    unittest.main()
