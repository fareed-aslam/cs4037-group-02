"""Exercise each live API route and save measured response times."""

import argparse
import csv
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def request(base_url, method, path, body=None, raw=False):
    payload = None
    if body is not None:
        payload = body.encode("utf-8") if raw else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        base_url.rstrip("/") + path,
        data=payload,
        method=method,
        headers={"content-type": "application/json"},
    )
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=15) as result:
            status = result.status
            data = json.load(result)
    except urllib.error.HTTPError as error:
        status = error.code
        data = json.load(error)
    elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
    return status, data, elapsed_ms


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("base_url", help="ApiEndpoint stack output")
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("test-results.csv"))
    args = parser.parse_args()
    rows = []

    def check(label, method, path, expected, body=None, raw=False):
        status, result, elapsed_ms = request(args.base_url, method, path, body, raw)
        rows.append({
            "utc_time": datetime.now(timezone.utc).isoformat(),
            "test": label,
            "method": method,
            "path": path,
            "expected_status": expected,
            "actual_status": status,
            "latency_ms": elapsed_ms,
        })
        print(f"{label}: HTTP {status}, {elapsed_ms} ms")
        if status != expected:
            raise AssertionError(f"{label}: expected {expected}, got {status}: {result}")
        return result

    created = check("create", "POST", "/items", 201, {"title": "Cloud Task 4", "description": "API test"})
    item_id = created["id"]
    try:
        fetched = check("read", "GET", f"/items/{item_id}", 200)
        assert fetched["title"] == "Cloud Task 4"
        updated = check("update", "PUT", f"/items/{item_id}", 200, {"title": "Updated Task 4"})
        assert updated["title"] == "Updated Task 4"
        check("invalid-json-error", "POST", "/items", 400, "{invalid", raw=True)
        check("missing-item", "GET", "/items/does-not-exist", 404)
    finally:
        check("delete", "DELETE", f"/items/{item_id}", 200)
    check("read-after-delete", "GET", f"/items/{item_id}", 404)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {args.out}")


if __name__ == "__main__":
    main()
