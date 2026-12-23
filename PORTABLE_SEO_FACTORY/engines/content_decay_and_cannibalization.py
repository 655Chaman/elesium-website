#!/usr/bin/env python3
"""
content_decay_and_cannibalization.py - Decay & Keyword Cannibalization Detector (v3.0)

Identifies two of the highest-ROI agency quick wins:
  1. Content Decay: Compares two GSC Page CSV exports (`--prev-csv` vs `--curr-csv`)
     to flag winners losing clicks, impressions, or average ranking position.
  2. Keyword Cannibalization: Analyzes either GSC query+page CSV exports OR local HTML
     page inventories (Title + H1 + Slug token Jaccard / cosine overlap) to detect
     pages fighting for the exact same commercial query and recommend:
       `MERGE_AND_301`, `DIFFERENTIATE_INTENT`, `REFRESH_CONTENT`, or `PRUNE_NOINDEX`.

Usage:
  python3 engines/content_decay_and_cannibalization.py --prev-csv q_prev.csv --curr-csv q_curr.csv --json
  python3 engines/content_decay_and_cannibalization.py --html-dir generated_pages --json
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

STOPWORDS: Set[str] = {
    "the", "and", "for", "with", "that", "this", "from", "your", "our", "are", "was",
    "were", "how", "what", "why", "when", "who", "best", "top", "into", "over", "more",
    "about", "have", "has", "will", "can", "you", "all", "new", "not", "but", "page",
}


def tokenize(text: str) -> List[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) > 2 and t not in STOPWORDS]


def parse_gsc_num(val: str) -> float:
    clean = str(val or "").replace(",", "").replace("%", "").strip()
    try:
        return float(clean)
    except ValueError:
        return 0.0


def load_gsc_rows(csv_path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for raw in reader:
            norm = {k.strip().lower(): v for k, v in raw.items() if k}
            key = norm.get("top pages") or norm.get("page") or norm.get("url") or norm.get("top queries") or norm.get("query") or ""
            if not key.strip():
                continue
            rows.append(
                {
                    "key": key.strip(),
                    "query": (norm.get("query") or norm.get("top queries") or "").strip(),
                    "page": (norm.get("page") or norm.get("top pages") or norm.get("url") or "").strip(),
                    "clicks": parse_gsc_num(norm.get("clicks", "0")),
                    "impressions": parse_gsc_num(norm.get("impressions", "0")),
                    "ctr": parse_gsc_num(norm.get("ctr", "0")),
                    "position": parse_gsc_num(norm.get("position", "0")),
                }
            )
    return rows


def detect_decay(prev_csv: Path, curr_csv: Path, min_prev_clicks: float = 10.0) -> List[Dict[str, Any]]:
    prev_map = {r["key"]: r for r in load_gsc_rows(prev_csv)}
    curr_map = {r["key"]: r for r in load_gsc_rows(curr_csv)}
    findings: List[Dict[str, Any]] = []

    for key, p in prev_map.items():
        if p["clicks"] < min_prev_clicks and p["impressions"] < 150:
            continue
        c = curr_map.get(key, {"clicks": 0.0, "impressions": 0.0, "position": 100.0, "ctr": 0.0})
        click_delta = c["clicks"] - p["clicks"]
        click_pct = round((click_delta / max(p["clicks"], 1.0)) * 100.0, 1)
        pos_delta = round(c["position"] - p["position"], 2)  # positive = worse
        if click_pct <= -20.0 or pos_delta >= 2.5:
            severity = "CRITICAL" if (click_pct <= -45.0 or pos_delta >= 6.0) else "HIGH"
            action = "FULL_REFRESH_AND_ANSWER_CAPSULE" if c["impressions"] >= 100 else "REBUILD_OR_CONSOLIDATE"
            findings.append(
                {
                    "target": key,
                    "severity": severity,
                    "prev_clicks": int(p["clicks"]),
                    "curr_clicks": int(c["clicks"]),
                    "click_change_pct": click_pct,
                    "prev_position": round(p["position"], 1),
                    "curr_position": round(c["position"], 1),
                    "position_drop": pos_delta,
                    "recommended_action": action,
                }
            )
    findings.sort(key=lambda x: x["click_change_pct"])
    return findings


def detect_gsc_cannibalization(query_page_csv: Path) -> List[Dict[str, Any]]:
    rows = load_gsc_rows(query_page_csv)
    by_query: Dict[str, List[Dict[str, Any]]] = {}
    for r in rows:
        if r["query"] and r["page"]:
            by_query.setdefault(r["query"].lower(), []).append(r)

    conflicts: List[Dict[str, Any]] = []
    for query, entries in by_query.items():
        if len(entries) < 2:
            continue
        entries.sort(key=lambda x: x["clicks"], reverse=True)
        total_imp = sum(e["impressions"] for e in entries)
        if total_imp < 50:
            continue
        top_share = (entries[0]["impressions"] / max(total_imp, 1.0)) * 100.0
        if top_share < 85.0:
            conflicts.append(
                {
                    "query": query,
                    "competing_urls": len(entries),
                    "total_impressions": int(total_imp),
                    "leader_url": entries[0]["page"],
                    "leader_impression_share_pct": round(top_share, 1),
                    "challenger_urls": [e["page"] for e in entries[1:4]],
                    "recommended_action": "MERGE_AND_301" if top_share < 65.0 else "DIFFERENTIATE_INTENT_AND_INTERNAL_LINKS",
                }
            )
    conflicts.sort(key=lambda x: x["total_impressions"], reverse=True)
    return conflicts


def cosine_similarity(c1: Counter, c2: Counter) -> float:
    common = set(c1.keys()) & set(c2.keys())
    num = sum(c1[k] * c2[k] for k in common)
    den = math.sqrt(sum(v * v for v in c1.values())) * math.sqrt(sum(v * v for v in c2.values()))
    return round(num / den, 4) if den else 0.0


def detect_html_cannibalization(html_dir: Path, threshold: float = 0.78) -> List[Dict[str, Any]]:
    files = sorted(html_dir.rglob("*.html"))
    docs: List[Tuple[str, Counter]] = []
    for f in files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        title_m = re.search(r"<title[^>]*>(.*?)</title>", txt, re.I | re.S)
        h1_m = re.search(r"<h1[^>]*>(.*?)</h1>", txt, re.I | re.S)
        signal_text = " ".join(
            [
                re.sub(r"<[^>]+>", " ", title_m.group(1)) if title_m else "",
                re.sub(r"<[^>]+>", " ", h1_m.group(1)) if h1_m else "",
                f.parent.name if f.name == "index.html" else f.stem,
            ]
        )
        toks = tokenize(signal_text)
        if toks:
            docs.append((str(f.relative_to(html_dir)), Counter(toks)))

    pairs: List[Dict[str, Any]] = []
    for i in range(len(docs)):
        for j in range(i + 1, len(docs)):
            sim = cosine_similarity(docs[i][1], docs[j][1])
            if sim >= threshold:
                pairs.append(
                    {
                        "page_a": docs[i][0],
                        "page_b": docs[j][0],
                        "title_h1_similarity": sim,
                        "recommended_action": "MERGE_AND_301" if sim >= 0.88 else "DIFFERENTIATE_INTENT",
                    }
                )
    pairs.sort(key=lambda x: x["title_h1_similarity"], reverse=True)
    return pairs


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Content Decay & Keyword Cannibalization Detector")
    parser.add_argument("--prev-csv", type=Path, default=None, help="Previous period GSC CSV")
    parser.add_argument("--curr-csv", type=Path, default=None, help="Current period GSC CSV")
    parser.add_argument("--query-page-csv", type=Path, default=None, help="GSC export with both query and page columns")
    parser.add_argument("--html-dir", type=Path, default=None, help="Directory of HTML pages to scan for intent overlap")
    parser.add_argument("--similarity-threshold", type=float, default=0.78)
    parser.add_argument("--min-prev-clicks", type=float, default=10.0)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    result: Dict[str, Any] = {
        "content_decay": [],
        "gsc_cannibalization": [],
        "html_intent_overlap": [],
    }
    if args.prev_csv and args.curr_csv:
        result["content_decay"] = detect_decay(args.prev_csv, args.curr_csv, args.min_prev_clicks)
    if args.query_page_csv:
        result["gsc_cannibalization"] = detect_gsc_cannibalization(args.query_page_csv)
    if args.html_dir:
        result["html_intent_overlap"] = detect_html_cannibalization(args.html_dir, args.similarity_threshold)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(
            f"[DECAY & CANNIBALIZATION] Decayed: {len(result['content_decay'])} | "
            f"GSC Conflicts: {len(result['gsc_cannibalization'])} | "
            f"HTML Overlap Pairs: {len(result['html_intent_overlap'])}"
        )
        for item in result["content_decay"][:5]:
            print(f"  [DECAY:{item['severity']}] {item['target']} ({item['click_change_pct']}% clicks, pos {item['prev_position']}->{item['curr_position']})")
        for item in result["html_intent_overlap"][:5]:
            print(f"  [OVERLAP:{item['title_h1_similarity']}] {item['page_a']} <-> {item['page_b']} ({item['recommended_action']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
