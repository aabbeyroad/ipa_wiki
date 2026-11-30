from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from worker.extractors import ExtractionError, extract_document


def main() -> int:
    parser = argparse.ArgumentParser(description="IPA WIKI 첨부파일 텍스트 추출기")
    parser.add_argument("file", type=Path)
    parser.add_argument("--no-ocr", action="store_true", help="PDF OCR을 사용하지 않습니다.")
    parser.add_argument("--text", action="store_true", help="JSON 대신 추출 텍스트만 출력합니다.")
    args = parser.parse_args()

    try:
        result = extract_document(args.file, enable_ocr=not args.no_ocr)
    except ExtractionError as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1

    if args.text:
        print(result.text)
    else:
        print(json.dumps({"status": "indexed", **result.to_dict()}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

