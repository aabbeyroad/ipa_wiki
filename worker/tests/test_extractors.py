from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile

import pymupdf
from openpyxl import Workbook

from worker.extractors import ExtractionError, extract_document, extract_hwp


class ExtractorTests(unittest.TestCase):
    def test_extracts_pdf_text(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.pdf"
            document = pymupdf.open()
            page = document.new_page()
            page.insert_text((72, 72), "Incheon Port public document")
            document.save(path)
            document.close()

            result = extract_document(path, enable_ocr=False)

        self.assertEqual(result.format, "pdf")
        self.assertEqual(result.page_count, 1)
        self.assertIn("Incheon Port public document", result.text)

    def test_extracts_xlsx_with_sheet_context(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "statistics.xlsx"
            workbook = Workbook()
            sheet = workbook.active
            sheet.title = "물동량"
            sheet.append(["연도", "TEU"])
            sheet.append([2026, 12345])
            workbook.save(path)

            result = extract_document(path)

        self.assertEqual(result.format, "xlsx")
        self.assertEqual(result.sheet_names, ["물동량"])
        self.assertIn("[시트: 물동량]", result.text)
        self.assertIn("2026\t12345", result.text)

    def test_extracts_hwpx_xml_sections(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "notice.hwpx"
            xml = '''<?xml version="1.0" encoding="UTF-8"?>
            <hs:sec xmlns:hs="urn:sec" xmlns:hp="urn:para">
              <hp:p><hp:run><hp:t>인천항</hp:t><hp:t>공개자료</hp:t></hp:run></hp:p>
            </hs:sec>'''.encode("utf-8")
            with ZipFile(path, "w", ZIP_DEFLATED) as archive:
                archive.writestr("Contents/section0.xml", xml)

            result = extract_document(path)

        self.assertEqual(result.format, "hwpx")
        self.assertIn("인천항", result.text)
        self.assertIn("공개자료", result.text)

    @patch("worker.extractors.shutil.which", return_value="/usr/bin/hwp5txt")
    @patch("worker.extractors.subprocess.run")
    def test_uses_hwp5txt_for_hwp(self, run_mock, _which_mock) -> None:
        run_mock.return_value = subprocess.CompletedProcess(
            args=["hwp5txt"], returncode=0, stdout="인천항 HWP 본문".encode(), stderr=b""
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "document.hwp"
            path.write_bytes(b"test fixture")
            result = extract_hwp(path)

        self.assertEqual(result.format, "hwp")
        self.assertIn("인천항 HWP 본문", result.text)

    def test_rejects_unknown_extension(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "archive.exe"
            path.write_bytes(b"not supported")
            with self.assertRaises(ExtractionError):
                extract_document(path)

    def test_rejects_file_larger_than_limit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "large.pdf"
            with path.open("wb") as file:
                file.seek(50 * 1024 * 1024)
                file.write(b"x")
            with self.assertRaisesRegex(ExtractionError, "50MB"):
                extract_document(path)


if __name__ == "__main__":
    unittest.main()

