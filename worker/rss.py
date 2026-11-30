from __future__ import annotations

import html
import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from datetime import timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse
from xml.etree import ElementTree

import yaml

MAX_FEED_BYTES = 10 * 1024 * 1024
ALLOWED_HOSTS = {"icpa.or.kr", "www.icpa.or.kr"}


class FeedError(RuntimeError):
    pass


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if text:
            self.parts.append(text)


@dataclass(frozen=True)
class FeedSource:
    name: str
    category: str
    board_key: int
    url: str


@dataclass(frozen=True)
class FeedItem:
    source_name: str
    category: str
    board_key: int
    title: str
    canonical_url: str
    published_at: str | None
    body_html: str
    body_text: str

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)


def load_sources(config_path: str | Path) -> list[FeedSource]:
    config = yaml.safe_load(Path(config_path).read_text(encoding="utf-8"))
    base_url = str(config["base_url"])
    sources = []
    for item in config["sources"]:
        board_key = int(item["board_key"])
        sources.append(FeedSource(
            name=str(item["name"]),
            category=str(item["category"]),
            board_key=board_key,
            url=f"{base_url}?boardKey={board_key}",
        ))
    return sources


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _child_text(element: ElementTree.Element, *names: str) -> str:
    allowed = {name.lower() for name in names}
    for child in element:
        if _local_name(child.tag) in allowed:
            return "".join(child.itertext()).strip()
    return ""


def _html_to_text(value: str) -> str:
    parser = _TextExtractor()
    parser.feed(html.unescape(value))
    return re.sub(r"\s+", " ", " ".join(parser.parts)).strip()


def _canonicalize_url(value: str) -> str:
    value = html.unescape(value.strip())
    parsed = urlparse(value)
    if parsed.hostname in ALLOWED_HOSTS and parsed.scheme == "http":
        return parsed._replace(scheme="https").geturl()
    return value


def _published_at(value: str) -> str | None:
    if not value:
        return None
    try:
        parsed = parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc).isoformat()
    except (TypeError, ValueError, OverflowError):
        return None


def decode_feed(payload: bytes) -> str:
    declaration = payload[:200].lower()
    encodings = ["euc-kr", "cp949", "utf-8"] if b"euc-kr" in declaration else ["utf-8", "euc-kr", "cp949"]
    for encoding in encodings:
        try:
            return payload.decode(encoding)
        except UnicodeDecodeError:
            continue
    return payload.decode(encodings[0], errors="replace")


def parse_feed(payload: bytes, source: FeedSource) -> list[FeedItem]:
    text = decode_feed(payload)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    try:
        root = ElementTree.fromstring(text)
    except ElementTree.ParseError as exc:
        raise FeedError(f"{source.name} RSS XML 파싱 실패: {exc}") from exc

    items: list[FeedItem] = []
    for element in root.iter():
        if _local_name(element.tag) != "item":
            continue
        title = _child_text(element, "title")
        link = _canonicalize_url(_child_text(element, "link"))
        body_html = _child_text(element, "encoded", "description")
        if not title or not link:
            continue
        items.append(FeedItem(
            source_name=source.name,
            category=source.category,
            board_key=source.board_key,
            title=title,
            canonical_url=link,
            published_at=_published_at(_child_text(element, "pubDate", "date")),
            body_html=body_html,
            body_text=_html_to_text(body_html),
        ))
    return items


def fetch_feed(source: FeedSource, *, timeout: int = 30) -> list[FeedItem]:
    parsed = urlparse(source.url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise FeedError(f"허용되지 않은 RSS 주소입니다: {source.url}")
    request = urllib.request.Request(source.url, headers={"User-Agent": "IPA-WIKI/0.1 public-data-indexer"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = response.read(MAX_FEED_BYTES + 1)
    except Exception as exc:
        raise FeedError(f"{source.name} RSS 요청 실패: {exc}") from exc
    if len(payload) > MAX_FEED_BYTES:
        raise FeedError(f"{source.name} RSS가 10MB 제한을 초과했습니다.")
    return parse_feed(payload, source)


def collect_sources(sources: Iterable[FeedSource], *, workers: int = 4) -> tuple[list[FeedItem], list[str]]:
    items: list[FeedItem] = []
    errors: list[str] = []
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {executor.submit(fetch_feed, source): source for source in sources}
        for future in as_completed(futures):
            source = futures[future]
            try:
                items.extend(future.result())
            except FeedError as exc:
                errors.append(str(exc))
            except Exception as exc:
                errors.append(f"{source.name} 예기치 않은 오류: {type(exc).__name__}")
    items.sort(key=lambda item: item.published_at or "", reverse=True)
    return items, errors

