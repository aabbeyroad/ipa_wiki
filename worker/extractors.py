from __future__ import annotations

import re
import shutil
import subprocess
import zipfile
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Callable
from xml.etree import ElementTree


class ExtractionError(RuntimeError):
    """파일 하나의 추출 실패를 나타내며 전체 수집을 중단하지 않는다."""


MAX_FILE_BYTES = 50 * 1024 * 1024
MAX_ARCHIVE_BYTES = 250 * 1024 * 1024
MAX_ARCHIVE_ENTRIES = 5_000


@dataclass
class ExtractionResult:
    text: str
    format: str
    page_count: int | None = None
    sheet_names: list[str] = field(default_factory=list)
    used_ocr: bool = False
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def normalize_text(value: str) -> str:
    value = value.replace("\x00", "").replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r" {2,}", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def extract_document(path: str | Path, *, enable_ocr: bool = True) -> ExtractionResult:
    file_path = Path(path)
    if not file_path.is_file():
        raise ExtractionError(f"파일을 찾을 수 없습니다: {file_path}")
    if file_path.stat().st_size > MAX_FILE_BYTES:
        raise ExtractionError("첨부파일 크기가 50MB 제한을 초과했습니다.")

    extractors: dict[str, Callable[[Path], ExtractionResult]] = {
        ".pdf": lambda item: extract_pdf(item, enable_ocr=enable_ocr),
        ".hwp": extract_hwp,
        ".hwpx": extract_hwpx,
        ".xls": extract_xls,
        ".xlsx": extract_xlsx,
        ".xlsm": extract_xlsx,
    }
    suffix = file_path.suffix.lower()
    extractor = extractors.get(suffix)
    if extractor is None:
        raise ExtractionError(f"지원하지 않는 첨부파일 형식입니다: {suffix or '(확장자 없음)'}")
    return extractor(file_path)


def extract_pdf(path: Path, *, enable_ocr: bool = True) -> ExtractionResult:
    try:
        import pymupdf
    except ImportError as exc:
        raise ExtractionError("PyMuPDF가 설치되어 있지 않습니다.") from exc

    warnings: list[str] = []
    texts: list[str] = []
    used_ocr = False
    ocr_language = _available_ocr_language() if enable_ocr else None
    if enable_ocr and not ocr_language:
        warnings.append("한국어/영어 OCR 언어팩을 찾지 못해 OCR을 건너뜁니다.")

    try:
        with pymupdf.open(path) as document:
            for page_number, page in enumerate(document, start=1):
                text = page.get_text("text", sort=True).strip()
                if ocr_language and len(text) < 20:
                    try:
                        text_page = page.get_textpage_ocr(language=ocr_language, dpi=200, full=True)
                        ocr_text = page.get_text("text", textpage=text_page, sort=True).strip()
                        if ocr_text:
                            text = ocr_text
                            used_ocr = True
                    except Exception as exc:  # OCR 환경 문제는 다른 페이지 추출을 막지 않는다.
                        warnings.append(f"{page_number}쪽 OCR 실패: {type(exc).__name__}")
                if text:
                    texts.append(f"[PDF {page_number}쪽]\n{text}")
            page_count = document.page_count
    except Exception as exc:
        raise ExtractionError(f"PDF 추출 실패: {exc}") from exc

    if not texts:
        warnings.append("추출 가능한 텍스트가 없습니다.")
    return ExtractionResult(
        text=normalize_text("\n\n".join(texts)),
        format="pdf",
        page_count=page_count,
        used_ocr=used_ocr,
        warnings=warnings,
    )


@lru_cache(maxsize=1)
def _available_ocr_language() -> str | None:
    """Return the best installed Tesseract language set without invoking OCR noisily."""
    executable = shutil.which("tesseract")
    if not executable:
        return None
    try:
        result = subprocess.run(
            [executable, "--list-langs"],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    languages = {line.strip() for line in result.stdout.splitlines() if line.strip()}
    if {"kor", "eng"}.issubset(languages):
        return "kor+eng"
    return None


def extract_xlsx(path: Path) -> ExtractionResult:
    _validate_archive(path)
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise ExtractionError("openpyxl이 설치되어 있지 않습니다.") from exc

    try:
        workbook = load_workbook(path, read_only=True, data_only=True)
        sections: list[str] = []
        for sheet in workbook.worksheets:
            rows: list[str] = []
            for row in sheet.iter_rows(values_only=True):
                values = [str(value).strip() for value in row if value is not None and str(value).strip()]
                if values:
                    rows.append("\t".join(values))
            sections.append(f"[시트: {sheet.title}]\n" + "\n".join(rows))
        sheet_names = list(workbook.sheetnames)
        workbook.close()
    except Exception as exc:
        raise ExtractionError(f"XLSX 추출 실패: {exc}") from exc

    return ExtractionResult(
        text=normalize_text("\n\n".join(sections)),
        format=path.suffix.lower().lstrip("."),
        sheet_names=sheet_names,
    )


def extract_xls(path: Path) -> ExtractionResult:
    try:
        import xlrd
    except ImportError as exc:
        raise ExtractionError("xlrd가 설치되어 있지 않습니다.") from exc

    try:
        workbook = xlrd.open_workbook(path, on_demand=True)
        sections: list[str] = []
        for sheet in workbook.sheets():
            rows: list[str] = []
            for row_index in range(sheet.nrows):
                values = [str(value).strip() for value in sheet.row_values(row_index) if str(value).strip()]
                if values:
                    rows.append("\t".join(values))
            sections.append(f"[시트: {sheet.name}]\n" + "\n".join(rows))
        sheet_names = workbook.sheet_names()
        workbook.release_resources()
    except Exception as exc:
        raise ExtractionError(f"XLS 추출 실패: {exc}") from exc

    return ExtractionResult(
        text=normalize_text("\n\n".join(sections)),
        format="xls",
        sheet_names=sheet_names,
    )


def extract_hwpx(path: Path) -> ExtractionResult:
    _validate_archive(path)
    try:
        with zipfile.ZipFile(path) as archive:
            section_names = sorted(
                name for name in archive.namelist()
                if re.fullmatch(r"Contents/section\d+\.xml", name, flags=re.IGNORECASE)
            )
            if not section_names:
                raise ExtractionError("HWPX 본문 섹션을 찾을 수 없습니다.")

            sections: list[str] = []
            for index, name in enumerate(section_names, start=1):
                root = ElementTree.fromstring(archive.read(name))
                fragments = [
                    node.text.strip()
                    for node in root.iter()
                    if node.tag.rsplit("}", 1)[-1] == "t" and node.text and node.text.strip()
                ]
                sections.append(f"[HWPX 섹션 {index}]\n" + "\n".join(fragments))
    except ExtractionError:
        raise
    except Exception as exc:
        raise ExtractionError(f"HWPX 추출 실패: {exc}") from exc

    return ExtractionResult(text=normalize_text("\n\n".join(sections)), format="hwpx")


def _validate_archive(path: Path) -> None:
    try:
        with zipfile.ZipFile(path) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ARCHIVE_ENTRIES:
                raise ExtractionError("압축파일 항목 수가 제한을 초과했습니다.")
            expanded_size = sum(entry.file_size for entry in entries)
            if expanded_size > MAX_ARCHIVE_BYTES:
                raise ExtractionError("압축 해제 크기가 250MB 제한을 초과했습니다.")
    except ExtractionError:
        raise
    except zipfile.BadZipFile as exc:
        raise ExtractionError(f"손상된 {path.suffix.upper()} 압축 구조입니다.") from exc


def _extract_hwp_preview(path: Path) -> str:
    try:
        import olefile
    except ImportError:
        return ""

    try:
        if not olefile.isOleFile(path):
            return ""
        with olefile.OleFileIO(path) as document:
            if not document.exists("PrvText"):
                return ""
            return document.openstream("PrvText").read().decode("utf-16le", errors="replace")
    except Exception:
        return ""


def extract_hwp(path: Path) -> ExtractionResult:
    preview = normalize_text(_extract_hwp_preview(path))
    hwp5txt = shutil.which("hwp5txt")
    warnings: list[str] = []

    if hwp5txt:
        try:
            completed = subprocess.run(
                [hwp5txt, str(path)],
                check=True,
                capture_output=True,
                timeout=120,
            )
            full_text = normalize_text(completed.stdout.decode("utf-8", errors="replace"))
            if full_text:
                return ExtractionResult(text=full_text, format="hwp", warnings=warnings)
        except subprocess.TimeoutExpired as exc:
            warnings.append("hwp5txt 제한시간 초과")
            if not preview:
                raise ExtractionError("HWP 추출 제한시간을 초과했습니다.") from exc
        except subprocess.CalledProcessError as exc:
            warnings.append("hwp5txt 변환 실패")
            if not preview:
                detail = exc.stderr.decode("utf-8", errors="replace").strip()
                raise ExtractionError(f"HWP 추출 실패: {detail or '알 수 없는 오류'}") from exc
    else:
        warnings.append("hwp5txt를 찾지 못해 미리보기 텍스트만 사용했습니다.")

    if preview:
        warnings.append("HWP 미리보기 텍스트는 본문 일부만 포함할 수 있습니다.")
        return ExtractionResult(text=preview, format="hwp", warnings=warnings)

    raise ExtractionError("HWP 텍스트를 추출할 수 없습니다. 암호화 또는 손상 여부를 확인하세요.")

