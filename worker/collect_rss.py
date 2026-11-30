from __future__ import annotations

import argparse
import json
from pathlib import Path

from worker.rss import collect_sources, load_sources


def main() -> int:
    parser = argparse.ArgumentParser(description="IPA 공식 RSS 16종 수집기")
    parser.add_argument("--config", type=Path, default=Path("config/rss-sources.yaml"))
    parser.add_argument("--output", type=Path, default=Path("work/rss-items.jsonl"))
    args = parser.parse_args()

    sources = load_sources(args.config)
    items, errors = collect_sources(sources)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(item.to_json() for item in items) + "\n", encoding="utf-8")

    summary = {"sources": len(sources), "items": len(items), "errors": errors, "output": str(args.output)}
    print(json.dumps(summary, ensure_ascii=False))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

