from __future__ import annotations

import html
import re
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse

from worker.extractors import ExtractionError, MAX_FILE_BYTES, extract_document

ALLOWED_HOSTS = {"icpa.or.kr", "www.icpa.or.kr"}
SUPPORTED_EXTENSIONS = {".pdf", ".hwp", ".hwpx", ".xls", ".xlsx", ".xlsm"}
MAX_ARTICLE_BYTES = 10 * 1024 * 1024


@dataclass(frozen=True)
class AttachmentLink:
    file_name: str
    url: str


class _AttachmentParser(HTMLParser):
    def __init__(self, article_url: str) -> None:
        super().__init__(convert_charrefs=True)
        self.article_url = article_url
        self.current_href: str | None = None
        self.current_text: list[str] = []
        self.links: list[AttachmentLink] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return
        href = dict(attrs).get("href")
        if href and "/jfile/readDownloadFile.do" in href:
            self.current_href = href
            self.current_text = []

    def handle_data(self, data: str) -> None:
        if self.current_href:
            self.current_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() != "a" or not self.current_href:
            return
        text = html.unescape(" ".join(self.current_text))
        text = re.sub(r"\s+", " ", text).strip()
        match = re.search(r"([^/\\]+\.(?:pdf|hwp|hwpx|xls|xlsx|xlsm))\b", text, re.IGNORECASE)
        if match:
            file_name = match.group(1).strip()
            self.links.append(AttachmentLink(file_name=file_name, url=urljoin(self.article_url, self.current_href)))
        self.current_href = None
        self.current_text = []


def _allowed_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and parsed.hostname in ALLOWED_HOSTS


def _fetch(url: str, max_bytes: int, *, timeout: int = 45) -> bytes:
    if not _allowed_url(url):
        raise ExtractionError(f"허용되지 않은 다운로드 주소입니다: {url}")
    parsed = urlparse(url)
    if parsed.scheme == "http":
        url = parsed._replace(scheme="https").geturl()
    request = urllib.request.Request(url, headers={"User-Agent": "IPA-WIKI/0.1 public-data-indexer"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = response.read(max_bytes + 1)
    except Exception as exc:
        raise ExtractionError(f"다운로드 실패: {type(exc).__name__}") from exc
    if len(payload) > max_bytes:
        raise ExtractionError(f"다운로드 크기가 {max_bytes // (1024 * 1024)}MB 제한을 초과했습니다.")
    return payload


def parse_attachment_links(article_html: str, article_url: str) -> list[AttachmentLink]:
    parser = _AttachmentParser(article_url)
    parser.feed(article_html)
    unique: dict[str, AttachmentLink] = {}
    for link in parser.links:
        if Path(link.file_name).suffix.lower() in SUPPORTED_EXTENSIONS:
            unique[link.url] = link
    return list(unique.values())


def discover_attachments(article_url: str) -> list[AttachmentLink]:
    payload = _fetch(article_url, MAX_ARTICLE_BYTES)
    try:
        article_html = payload.decode("utf-8")
    except UnicodeDecodeError:
        article_html = payload.decode("cp949", errors="replace")
    return parse_attachment_links(article_html, article_url)


def extract_attachment(link: AttachmentLink) -> tuple[dict[str, object], str]:
    suffix = Path(link.file_name).suffix.lower()
    try:
        payload = _fetch(link.url, MAX_FILE_BYTES)
        with tempfile.NamedTemporaryFile(suffix=suffix) as temporary:
            temporary.write(payload)
            temporary.flush()
            result = extract_document(temporary.name)
        record = {
            "file_name": link.file_name,
            "url": link.url,
            "format": result.format,
            "status": "indexed",
            "page_count": result.page_count,
            "sheet_names": result.sheet_names,
            "used_ocr": result.used_ocr,
            "warnings": result.warnings,
        }
        return record, result.text
    except ExtractionError as exc:
        record = {
            "file_name": link.file_name,
            "url": link.url,
            "format": suffix.lstrip("."),
            "status": "failed",
            "error": str(exc),
        }
        return record, ""


def enrich_items_with_attachments(
    items: list[dict[str, object]], *, workers: int = 3
) -> tuple[list[dict[str, object]], list[str]]:
    errors: list[str] = []
    previous: dict[str, dict[str, object]] = {}
    for item in items:
        attachment_text = str(item.get("attachment_text", ""))
        for record in item.get("attachments", []):
            warnings = record.get("warnings", []) if isinstance(record, dict) else []
            ocr_was_skipped = any("OCR을 건너뜁니다" in str(warning) for warning in warnings)
            if (
                isinstance(record, dict)
                and record.get("url")
                and record.get("status") == "indexed"
                and not ocr_was_skipped
            ):
                previous[str(record["url"])] = record

    def process_item(item: dict[str, object]) -> dict[str, object]:
        article_url = str(item["canonical_url"])
        try:
            links = discover_attachments(article_url)
        except ExtractionError as exc:
            errors.append(f"{article_url}: {exc}")
            return item

        records: list[dict[str, object]] = []
        texts: list[str] = [str(item.get("attachment_text", ""))] if item.get("attachment_text") else []
        for link in links:
            cached = previous.get(link.url)
            if cached:
                records.append(cached)
                continue
            record, text = extract_attachment(link)
            records.append(record)
            if text:
                texts.append(f"[첨부파일: {link.file_name}]\n{text}")
        item["attachments"] = records
        if texts:
            item["attachment_text"] = "\n\n".join(texts)
        return item

    enriched: list[dict[str, object]] = []
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(process_item, item) for item in items]
        for future in as_completed(futures):
            enriched.append(future.result())
    enriched.sort(key=lambda item: str(item.get("published_at") or ""), reverse=True)
    return enriched, errors

