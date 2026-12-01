from __future__ import annotations
import hashlib, json, os, time, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

DEFAULT_CONFIG = Path("config/openapi-sources.json")

def load_sources(path=DEFAULT_CONFIG):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data.get("sources", [])

def xml_value(node):
    children = list(node)
    if not children: return (node.text or "").strip()
    out = {}
    for child in children:
        key = child.tag.rsplit("}", 1)[-1]
        value = xml_value(child)
        if key in out: out[key] = out[key] if isinstance(out[key], list) else [out[key]]; out[key].append(value)
        else: out[key] = value
    return out

def parse_response(raw, content_type):
    text = raw.decode("utf-8", errors="replace").lstrip("\ufeff")
    if "json" in content_type.lower() or text.startswith(("{", "[")): return json.loads(text)
    return xml_value(ET.fromstring(text))

def find_records(value):
    if isinstance(value, list): return [x for x in value if isinstance(x, dict)]
    if isinstance(value, dict):
        for key in ("item", "items", "row", "rows", "data", "result", "results"):
            if key in value:
                found = find_records(value[key])
                if found: return found
        for child in value.values():
            found = find_records(child)
            if found: return found
        return [value]
    return []

def text_value(value):
    if isinstance(value, dict): return " ".join(f"{k}: {text_value(v)}" for k, v in value.items())
    if isinstance(value, list): return " ".join(text_value(v) for v in value)
    return str(value or "").strip()

def request_json(endpoint, key, page, rows, retries=3):
    params = urllib.parse.urlencode({"serviceKey": key, "pageNo": page, "numOfRows": rows})
    url = endpoint.rstrip("/") + "?" + params
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json, application/xml"})
            with urllib.request.urlopen(req, timeout=30) as response:
                return parse_response(response.read(), response.headers.get("Content-Type", ""))
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ET.ParseError, json.JSONDecodeError):
            if attempt + 1 == retries: raise
            time.sleep(2 ** attempt)

def collect_sources(config=DEFAULT_CONFIG, service_key=None, max_pages=3, rows=100):
    key = service_key if service_key is not None else os.getenv("DATA_GO_KR_SERVICE_KEY", "")
    if not key: return [], ["DATA_GO_KR_SERVICE_KEY is not configured"]
    items, errors, seen = [], [], set()
    for source in load_sources(config):
        for operation in source.get("operations", []):
            endpoint = source["base_url"].rstrip("/") + "/" + operation.lstrip("/")
            for page in range(1, max_pages + 1):
                try: payload = request_json(endpoint, key, page, rows)
                except Exception as exc: errors.append(f"{source['id']}:{operation}:{type(exc).__name__}"); break
                records = find_records(payload)
                if not records: break
                for record in records:
                    digest = hashlib.sha256(json.dumps(record, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20]
                    canonical = f"{source['detail_url']}#record-{digest}"
                    if canonical in seen: continue
                    seen.add(canonical)
                    items.append({"source_type":"openapi","source_name":source["title"],"api_id":source["id"],"api_operation":operation,"category":"공공데이터 OpenAPI","title":f"{source['title']} · {operation.lstrip('/')}","canonical_url":canonical,"published_at":None,"body_text":text_value(record),"attachments":[],"attachment_text":""})
                if len(records) < rows: break
    return items, errors

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--output", type=Path, default=Path("work/openapi-items.json"))
    args = parser.parse_args()
    items, errors = collect_sources(args.config)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"items": items, "errors": errors}, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"items": len(items), "errors": len(errors)}, ensure_ascii=False))
    raise SystemExit(1 if errors else 0)
