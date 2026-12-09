#!/usr/bin/env python3
"""
portable_instant_indexer.py — Zero-Dependency IndexNow & Search Engine Pinger

Broadcasts newly created or updated URLs to the live IndexNow API network
(Bing, Yandex, Seznam, and participating AI search engines) for instant discovery.
Fails gracefully if indexnow_key is not configured in project_config.json.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
DEFAULT_CONFIG_PATH = BASE_DIR / "project_config.json"


def main():
    parser = argparse.ArgumentParser(description="Portable Instant IndexNow Broadcaster")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="Path to project_config.json")
    parser.add_argument("--dry-run", action="store_true", help="Preview payload without submitting to IndexNow")
    args = parser.parse_args()

    print("=" * 70)
    print("   PORTABLE INSTANT INDEXNOW & SEARCH ENGINE PINGER")
    print("=" * 70)

    if not args.config.exists():
        print(f"Error: {args.config} not found. Run setup_wizard.py first.")
        sys.exit(1)

    with open(args.config, "r", encoding="utf-8") as f:
        config = json.load(f)

    domain_url = config.get("domain_url", "").strip().rstrip("/")
    if not domain_url:
        print("Error: 'domain_url' is not configured in project_config.json.")
        sys.exit(1)

    key = config.get("indexnow_key", "").strip()
    if not key:
        print("Notice: 'indexnow_key' is not configured in project_config.json. Skipping IndexNow broadcast.")
        print("Tip: Run `python3 setup_wizard.py` or set `indexnow_key` in project_config.json to enable Bing/Yandex IndexNow.")
        sys.exit(0 if args.dry_run else 1)

    host = domain_url.replace("https://", "").replace("http://", "").split("/")[0]
    queue_file = BASE_DIR / "keywords_queue.json"
    urls = [f"{domain_url}/", f"{domain_url}/solutions/"]
    if queue_file.exists():
        with open(queue_file, "r", encoding="utf-8") as f:
            queue = json.load(f)
            for item in queue:
                slug = item.get("slug", "").strip("/")
                if slug:
                    urls.append(f"{domain_url}/solutions/{slug}/")

    print(f"Target Host: {host}")
    print(f"IndexNow Key: {key[:4]}...{key[-4:]}" if len(key) > 8 else "IndexNow Key: [configured]")
    print(f"Total URLs to Broadcast: {len(urls)}")

    payload = {
        "host": host,
        "key": key,
        "keyLocation": f"{domain_url}/{key}.txt",
        "urlList": urls,
    }

    if args.dry_run:
        print("[DRY-RUN] IndexNow broadcast skipped. Sample URLs:")
        for u in urls[:5]:
            print(f"  - {u}")
        sys.exit(0)

    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status = resp.status
            print(f"IndexNow API Response: HTTP {status} - OK (URLs submitted successfully)")
    except urllib.error.HTTPError as e:
        print(f"IndexNow API Response: HTTP {e.code} - {e.reason}")
        sys.exit(1)
    except Exception as e:
        print(f"Network error during IndexNow broadcast: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
