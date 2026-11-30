from __future__ import annotations

import json
import os
import sys


def main() -> int:
    required = ["SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"]
    missing = [name for name in required if not os.environ.get(name)]
    if missing:
        print(json.dumps({
            "status": "skipped",
            "reason": "Supabase 연결 전입니다.",
            "missing": missing,
        }, ensure_ascii=False))
        return 0

    print(json.dumps({
        "status": "pending_implementation",
        "reason": "Supabase 프로젝트 연결 후 다운로드·업데이트 로직을 활성화합니다.",
    }, ensure_ascii=False), file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

