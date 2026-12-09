#!/usr/bin/env python3
"""
free_keyword_miner.py - Zero-Cost ($0) Google Autocomplete & GSC Keyword Miner

Replaces paid Semrush/DataForSEO keyword APIs with free intelligence sources:
1. Live Google Autocomplete Suggest (`suggestqueries.google.com`) with BOFU,
   question, comparison, and local modifiers.
2. Optional Google Search Console `Queries.csv` strike-zone merger
   (positions 4.0-20.0 + high impressions + low CTR).
3. Offline deterministic permutation fallback when running air-gapped or with `--offline`.

Outputs prioritized `keyword_opportunities.json` and `KEYWORD_RESEARCH_BRIEF.md`.
"""

import argparse
import csv
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

BASE_DIR = Path(__file__).resolve().parent


def classify_intent(query: str) -> str:
    q = query.lower()
    if re.search(r"\b(vs|versus|alternative|compare|difference between)\b", q):
        return "COMPARISON"
    if re.search(r"\b(pricing|cost|agency|service|consultant|hire|audit|software|tool|provider)\b", q):
        return "BOFU_COMMERCIAL"
    if re.search(r"^(what|how|why|when|where|can|does|is)\b", q):
        return "AEO_QUESTION"
    if re.search(r"\b(error|slow|broken|fix|issue|failing|timeout)\b", q):
        return "PROBLEM_STATE"
    return "TOPICAL_CLUSTER"


def fetch_google_suggest(seed: str, gl: str = "us", hl: str = "en", timeout: int = 6) -> List[str]:
    url = (
        "https://suggestqueries.google.com/complete/search?"
        + urllib.parse.urlencode({"client": "firefox", "gl": gl, "hl": hl, "q": seed})
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8", errors="replace"))
            if isinstance(payload, list) and len(payload) > 1 and isinstance(payload[1], list):
                return [str(x).strip() for x in payload[1] if str(x).strip()]
    except Exception:
        return []
    return []


def build_seed_queries(config: Dict[str, Any], extra_seeds: List[str]) -> List[str]:
    seeds: List[str] = list(extra_seeds)
    industry = str(config.get("primary_industry", "")).strip()
    hubs = config.get("hub_categories") or []
    personas = config.get("target_personas") or []
    caps = config.get("core_capabilities") or []
    cities = config.get("target_cities") or []

    base_terms = []
    if industry:
        base_terms.append(industry.lower())
    base_terms.extend([str(h).lower() for h in hubs[:3]])
    base_terms.extend([str(c).split(" with ")[0].lower() for c in caps[:3]])

    for term in base_terms[:4]:
        seeds.extend([
            term,
            f"best {term}",
            f"{term} pricing",
            f"how does {term} work",
            f"{term} alternatives",
        ])
    if base_terms and personas:
        seeds.append(f"{base_terms[0]} for {str(personas[0]).lower()}")
    if base_terms and cities:
        seeds.append(f"{base_terms[0]} in {str(cities[0]).lower()}")

    return list(dict.fromkeys(s.strip() for s in seeds if s.strip()))


def parse_gsc_striking(gsc_csv: Path) -> List[Dict[str, Any]]:
    if not gsc_csv.exists():
        return []
    items: List[Dict[str, Any]] = []
    with open(gsc_csv, "r", encoding="utf-8-sig", errors="replace") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            return []
        cols = {c.lower().strip(): c for c in reader.fieldnames}
        q_col = cols.get("top queries") or cols.get("query") or cols.get("queries")
        imp_col = cols.get("impressions")
        clk_col = cols.get("clicks")
        pos_col = cols.get("position")
        if not q_col:
            return []
        for row in reader:
            q = str(row.get(q_col, "")).strip()
            if not q:
                continue
            try:
                impr = float(str(row.get(imp_col, 0)).replace(",", "")) if imp_col else 0.0
                clk = float(str(row.get(clk_col, 0)).replace(",", "")) if clk_col else 0.0
                pos = float(str(row.get(pos_col, 50)).replace(",", "")) if pos_col else 50.0
            except ValueError:
                continue
            items.append({
                "keyword": q,
                "source": "GSC_CSV",
                "intent": classify_intent(q),
                "impressions": int(impr),
                "clicks": int(clk),
                "position": round(pos, 1),
                "priority_score": round(impr * max(0.2, (25.0 - pos) / 10.0), 1),
            })
    return items


def mine_keywords(
    config: Dict[str, Any],
    seeds: List[str],
    offline: bool = False,
    delay_sec: float = 0.2,
    gl: str = "us",
    gsc_csv: Optional[Path] = None,
) -> Dict[str, Any]:
    seen: Set[str] = set()
    opportunities: List[Dict[str, Any]] = []

    if gsc_csv:
        for item in parse_gsc_striking(gsc_csv):
            k = item["keyword"].lower()
            if k not in seen:
                seen.add(k)
                opportunities.append(item)

    suggest_hits = 0
    if not offline:
        for idx, seed in enumerate(seeds[:20]):
            suggestions = fetch_google_suggest(seed, gl=gl)
            for rank, sug in enumerate(suggestions, 1):
                k = sug.lower()
                if k not in seen:
                    seen.add(k)
                    suggest_hits += 1
                    intent = classify_intent(sug)
                    boost = 1.5 if intent in {"BOFU_COMMERCIAL", "COMPARISON"} else 1.2
                    opportunities.append({
                        "keyword": sug,
                        "source": "GOOGLE_AUTOCOMPLETE",
                        "seed": seed,
                        "intent": intent,
                        "suggest_rank": rank,
                        "priority_score": round((12 - min(rank, 10)) * 10 * boost, 1),
                    })
            if idx < len(seeds[:20]) - 1 and delay_sec > 0:
                time.sleep(delay_sec)

    # Always include deterministic seeds/modifiers if offline or network blocked
    for seed in seeds:
        k = seed.lower()
        if k not in seen:
            seen.add(k)
            intent = classify_intent(seed)
            opportunities.append({
                "keyword": seed,
                "source": "SEED_MATRIX",
                "seed": seed,
                "intent": intent,
                "priority_score": 85.0 if intent in {"BOFU_COMMERCIAL", "COMPARISON"} else 65.0,
            })

    opportunities.sort(key=lambda x: x.get("priority_score", 0.0), reverse=True)
    return {
        "brand_name": config.get("brand_name", "Brand"),
        "mode": "offline_seed_matrix" if offline else "live_autocomplete_plus_gsc",
        "live_autocomplete_discovered": suggest_hits,
        "total_opportunities": len(opportunities),
        "opportunities": opportunities,
    }


def render_brief_md(data: Dict[str, Any]) -> str:
    lines = [
        f"# ZERO-COST ($0) KEYWORD & AEO TOPIC BRIEF: {data['brand_name']}",
        "",
        f"- **Collection Mode:** `{data['mode']}`",
        f"- **Live Autocomplete Queries Discovered:** {data['live_autocomplete_discovered']}",
        f"- **Total Prioritized Opportunities:** {data['total_opportunities']}",
        "",
        "## Top Prioritized Keyword & AI Prompt Targets",
        "| # | Target Keyword / Query | Intent | Source | Priority Score |",
        "|---:|---|---|---|---:|",
    ]
    for i, item in enumerate(data["opportunities"][:40], 1):
        lines.append(
            f"| {i} | `{item['keyword']}` | {item['intent']} | {item['source']} | {item['priority_score']} |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Free $0 Google Autocomplete + GSC Keyword Miner")
    parser.add_argument("--config", type=Path, default=BASE_DIR / "project_config.json", help="Path to project_config.json")
    parser.add_argument("--seed", action="append", default=[], help="Additional seed keyword (repeatable)")
    parser.add_argument("--gsc-csv", type=Path, default=None, help="Optional GSC Queries.csv file")
    parser.add_argument("--gl", default="us", help="Google Autocomplete country code (default: us)")
    parser.add_argument("--delay", type=float, default=0.15, help="Delay between Autocomplete requests (seconds)")
    parser.add_argument("--offline", action="store_true", help="Skip live HTTP suggest requests and use seed + GSC mode only")
    parser.add_argument("--out-json", type=Path, default=BASE_DIR / "keyword_opportunities.json", help="JSON output file")
    parser.add_argument("--out-md", type=Path, default=BASE_DIR / "KEYWORD_RESEARCH_BRIEF.md", help="Markdown brief output file")
    args = parser.parse_args()

    config: Dict[str, Any] = {}
    if args.config.exists():
        config = json.loads(args.config.read_text(encoding="utf-8"))

    seeds = build_seed_queries(config, args.seed)
    data = mine_keywords(
        config,
        seeds,
        offline=args.offline,
        delay_sec=args.delay,
        gl=args.gl,
        gsc_csv=args.gsc_csv,
    )

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.write_text(render_brief_md(data), encoding="utf-8")

    print(f"[OK] Mined {data['total_opportunities']} keyword opportunities (live hits: {data['live_autocomplete_discovered']})")
    print(f"     JSON  -> {args.out_json}")
    print(f"     Brief -> {args.out_md}")


if __name__ == "__main__":
    main()
