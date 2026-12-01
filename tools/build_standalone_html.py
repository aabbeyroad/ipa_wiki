from __future__ import annotations

import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "tools" / "index.template.html"
STYLES = ROOT / "assets" / "styles.css"
APP = ROOT / "assets" / "app.js"
OUTPUT = ROOT / "index.html"


def build_html() -> str:
    html = TEMPLATE.read_text(encoding="utf-8")
    styles = STYLES.read_text(encoding="utf-8").replace("</style", "<\\/style")
    app = APP.read_text(encoding="utf-8").replace("</script", "<\\/script")
    html = html.replace(
        '<link rel="stylesheet" href="assets/styles.css">',
        f"<!-- CSS is inlined for phone and tablet file viewers. -->\n  <style>\n{styles}</style>",
    )
    html = html.replace(
        '<script defer src="assets/app.js"></script>',
        "<!-- App code is inlined so index.html works as a single online file. -->\n"
        "  <script>\n"
        "  document.addEventListener(\"DOMContentLoaded\", function () {\n"
        f"{app}\n"
        "  });\n"
        "  </script>",
    )
    return html


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the standalone IPA WIKI HTML file")
    parser.add_argument("--check", action="store_true", help="Fail if index.html is not up to date")
    args = parser.parse_args()
    generated = build_html()
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text(encoding="utf-8") != generated:
            raise SystemExit("index.html is stale; run python3 tools/build_standalone_html.py")
        print("Standalone HTML is up to date.")
        return 0
    OUTPUT.write_text(generated, encoding="utf-8")
    print(f"Wrote {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
