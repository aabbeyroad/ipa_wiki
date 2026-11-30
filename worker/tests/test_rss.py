from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from worker.rss import FeedSource, load_sources, parse_feed


class RssTests(unittest.TestCase):
    def test_loads_all_configured_sources(self) -> None:
        sources = load_sources("config/rss-sources.yaml")
        self.assertEqual(len(sources), 16)
        self.assertEqual(sources[0].board_key, 381)
        self.assertTrue(sources[-1].url.endswith("boardKey=222"))

    def test_parses_euc_kr_feed_and_canonicalizes_link(self) -> None:
        source = FeedSource("새소식", "모두의 인천항", 213, "https://www.icpa.or.kr/rss")
        xml = '''<?xml version="1.0" encoding="euc-kr"?>
        <rss xmlns:content="http://purl.org/rss/1.0/modules/content/" version="2.0">
          <channel><item>
            <title>인천항 새소식</title>
            <link>http://www.icpa.or.kr/article/view.do?articleKey=1&amp;boardKey=213</link>
            <content:encoded>&lt;p&gt;공개 &lt;strong&gt;본문&lt;/strong&gt;&lt;/p&gt;</content:encoded>
            <pubDate>Mon, 30 Nov 2026 01:42:18 GMT</pubDate>
          </item></channel>
        </rss>'''.encode("euc-kr")

        items = parse_feed(xml, source)

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "인천항 새소식")
        self.assertTrue(items[0].canonical_url.startswith("https://www.icpa.or.kr/"))
        self.assertEqual(items[0].body_text, "공개 본문")
        self.assertEqual(items[0].published_at, "2026-11-30T01:42:18+00:00")

    def test_config_can_be_loaded_from_another_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "feeds.yaml"
            path.write_text(
                "base_url: https://www.icpa.or.kr/feed\nsources:\n"
                "  - { name: test, category: notice, board_key: 1 }\n",
                encoding="utf-8",
            )
            sources = load_sources(path)
        self.assertEqual(sources[0].url, "https://www.icpa.or.kr/feed?boardKey=1")


if __name__ == "__main__":
    unittest.main()

