from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from worker.build_search_index import build_index, read_index, write_index
from worker.rss import FeedItem, FeedSource


class BuildSearchIndexTests(unittest.TestCase):
    @patch("worker.build_search_index.collect_sources")
    @patch("worker.build_search_index.load_sources")
    def test_preserves_existing_attachment_text(self, load_mock, collect_mock) -> None:
        load_mock.return_value = [FeedSource("새소식", "알림", 213, "https://www.icpa.or.kr/feed")]
        collect_mock.return_value = ([FeedItem(
            source_name="새소식",
            category="알림",
            board_key=213,
            title="새 제목",
            canonical_url="https://www.icpa.or.kr/article/1",
            published_at="2026-11-30T00:00:00+00:00",
            body_html="<p>본문</p>",
            body_text="본문",
        )], [])

        with tempfile.TemporaryDirectory() as directory:
            previous_path = Path(directory) / "index.json"
            previous_path.write_text(json.dumps({"items": [{
                "canonical_url": "https://www.icpa.or.kr/article/1",
                "attachments": [{"file_name": "자료.hwp"}],
                "attachment_text": "첨부 본문",
            }]}), encoding="utf-8")
            result = build_index(Path("unused"), previous_path)

        item = result["items"][0]
        self.assertEqual(item["attachment_text"], "첨부 본문")
        self.assertEqual(item["attachments"][0]["file_name"], "자료.hwp")

    def test_round_trips_browser_javascript_index(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "search-index.js"
            expected = {"item_count": 1, "items": [{"title": "인천항"}]}
            write_index(path, expected)
            result = read_index(path)

        self.assertEqual(result, expected)


if __name__ == "__main__":
    unittest.main()

