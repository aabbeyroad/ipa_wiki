from __future__ import annotations

import unittest

from worker.attachments import parse_attachment_links


class AttachmentTests(unittest.TestCase):
    def test_parses_supported_download_links(self) -> None:
        article_url = "https://www.icpa.or.kr/article/view.do?articleKey=1"
        markup = '''
        <a href="/jfile/readDownloadFile.do?fileId=abc&amp;fileSeq=1" class="btn_down">
          인천항 통계.xlsx <img alt="xlsx파일" />
        </a>
        <a href="/jfile/readDownloadFile.do?fileId=def&amp;fileSeq=2">보도자료.hwp</a>
        <a href="/images/logo.png">logo.png</a>
        '''
        links = parse_attachment_links(markup, article_url)
        self.assertEqual([link.file_name for link in links], ["인천항 통계.xlsx", "보도자료.hwp"])
        self.assertTrue(links[0].url.startswith("https://www.icpa.or.kr/jfile/"))


if __name__ == "__main__":
    unittest.main()

