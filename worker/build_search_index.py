from __future__ import annotations

import argparse
import json
from pathlib import Path

from worker.rss import collect_sources, load_sources
from worker.attachments import enrich_items_with_attachments

JS_PREFIX = "window.IPA_SEARCH_INDEX = "


def build_index(
    config: Path, previous_path: Path | None = None, *, include_attachments: bool = False
) -> dict[str, object]:
    sources = load_sources(config)
    items, errors = collect_sources(sources)
    if errors:
        raise RuntimeError("RSS 수집 실패: " + "; ".join(errors))

    previous_by_url: dict[str, dict[str, object]] = {}
    if previous_path and previous_path.is_file():
        previous = read_index(previous_path)
        previous_by_url = {item["canonical_url"]: item for item in previous.get("items", [])}

    indexed_items: list[dict[str, object]] = []
    for item in items:
        previous_item = previous_by_url.get(item.canonical_url, {})
        indexed_items.append({
            "source_name": item.source_name,
            "category": item.category,
            "board_key": item.board_key,
            "title": item.title,
            "canonical_url": item.canonical_url,
            "published_at": item.published_at,
            "body_text": item.body_text,
            "attachments": previous_item.get("attachments", []),
            "attachment_text": previous_item.get("attachment_text", ""),
        })

    attachment_errors: list[str] = []
    if include_attachments:
        indexed_items, attachment_errors = enrich_items_with_attachments(indexed_items)

    latest = max((item.published_at or "" for item in items), default="") or None
    return {
        "version": 1,
        "item_count": len(indexed_items),
        "latest_published_at": latest,
        "attachment_errors": attachment_errors,
        "items": indexed_items,
    }


def read_index(path: Path) -> dict[str, object]:
    payload = path.read_text(encoding="utf-8").strip()
    if path.suffix.lower() == ".js":
        if not payload.startswith(JS_PREFIX) or not payload.endswith(";"):
            raise ValueError(f"알 수 없는 JavaScript 색인 형식입니다: {path}")
        payload = payload[len(JS_PREFIX):-1]
    return json.loads(payload)


def write_index(path: Path, index: dict[str, object]) -> None:
    serialized = json.dumps(index, ensure_ascii=False, separators=(",", ":"))
    if path.suffix.lower() == ".js":
        serialized = f"{JS_PREFIX}{serialized};"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(serialized + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="DB 없는 IPA WIKI 정적 검색 색인 생성기")
    parser.add_argument("--config", type=Path, default=Path("config/rss-sources.yaml"))
    parser.add_argument("--output", type=Path, default=Path("data/search-index.js"))
    parser.add_argument("--include-attachments", action="store_true")
    args = parser.parse_args()

    index = build_index(args.config, args.output, include_attachments=args.include_attachments)
    write_index(args.output, index)
    print(json.dumps({
        "status": "ok",
        "items": index["item_count"],
        "latest_published_at": index["latest_published_at"],
        "attachment_errors": len(index["attachment_errors"]),
        "output": str(args.output),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

