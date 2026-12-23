#!/usr/bin/env python3
"""
content_brief_and_calendar.py - 90-Day Editorial Calendar & SEO/GEO Brief Engine (v3.0)

Turns keywords + personas + pillars into writer-ready agency production assets:
  - 90-Day Multi-Channel Editorial Calendar (`editorial_calendar_90d.csv` + `.md`)
  - Detailed SEO + GEO Content Briefs (`briefs/*.md`) with:
      * Exact URL slug, Title, H1, Funnel Stage (BOFU / MOFU / TOFU), Word Count Target
      * 40-50w Answer Capsule prompt + 5 Query Fan-Out sub-queries
      * Structured H2/H3 outline, recommended Schema.org type, internal link targets
      * Required E-E-A-T proof / non-fit honesty block + 7-channel repurposing checklist

Usage:
  python3 engines/content_brief_and_calendar.py --config examples/sample_project_config.json --out-dir dist/content --json
"""

from __future__ import annotations

import argparse
import csv
import datetime
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-") or "topic"


def build_calendar_items(config: Dict[str, Any], weeks: int = 12, items_per_week: int = 3) -> List[Dict[str, Any]]:
    brand = config.get("brand_name", "Client")
    domain = config.get("domain_url", "https://example.com").rstrip("/")
    caps = config.get("hub_categories") or config.get("core_capabilities") or ["Core Platform", "Workflow Automation", "Analytics"]
    personas = config.get("target_personas") or ["Founders", "CTOs", "Operations Leads"]
    competitors = config.get("competitors") or ["Legacy Vendor", "Manual Spreadsheets"]
    start_date = datetime.date.today()

    templates = [
        ("BOFU", "Commercial Solution", "{cap} for {persona}", "/solutions/{slug}/", 450, "Service"),
        ("BOFU", "Comparison", "{brand} vs {comp}: Honest {cap} Comparison", "/compare/{slug}/", 1100, "WebPage"),
        ("MOFU", "Support / Fan-Out Hub", "How to Evaluate {cap} Without Hidden Lock-In", "/support/{slug}/", 900, "TechArticle"),
        ("TOFU", "Original Data / Listicle", "Top {cap} Benchmarks & Implementation Checklist", "/guides/{slug}/", 1800, "ItemList"),
    ]

    items: List[Dict[str, Any]] = []
    idx = 0
    for w in range(weeks):
        for slot in range(items_per_week):
            stage, ctype, title_tmpl, route_tmpl, words, schema_type = templates[idx % len(templates)]
            cap = caps[idx % len(caps)]
            persona = personas[(idx // 2) % len(personas)]
            comp = competitors[idx % len(competitors)]
            title = title_tmpl.format(cap=cap, persona=persona, brand=brand, comp=comp)
            slug = slugify(title)
            pub_date = start_date + datetime.timedelta(days=w * 7 + slot * 2)
            items.append(
                {
                    "id": f"BRIEF-{idx + 1:03d}",
                    "week": w + 1,
                    "publish_date": pub_date.isoformat(),
                    "funnel_stage": stage,
                    "content_type": ctype,
                    "title": title,
                    "target_keyword": title.split(":")[0].lower(),
                    "canonical_url": domain + route_tmpl.format(slug=slug),
                    "slug": slug,
                    "target_words": words,
                    "schema_type": schema_type,
                    "persona": persona,
                    "repurpose_channels": "LinkedIn, X Thread, Email Drop, 45s Short Video, Reddit Value Post",
                    "owner_role": "Senior Writer + SEO Strategist",
                }
            )
            idx += 1
    return items


def render_brief_md(item: Dict[str, Any], brand: str) -> str:
    kw = item["target_keyword"]
    return f"""# Content Brief {item['id']}: {item['title']}

- **Target Publish Date:** {item['publish_date']} (Week {item['week']})
- **Funnel Stage / Type:** `{item['funnel_stage']}` — {item['content_type']}
- **Exact Target Keyword:** `{kw}`
- **Canonical URL:** `{item['canonical_url']}`
- **Word Count Target:** `{item['target_words']}` words (strict zero fluff / zero banned AI clichés)
- **Recommended Schema.org `@graph`:** `BreadcrumbList` + `{item['schema_type']}` + `Organization`
- **Primary Buyer Persona:** {item['persona']}

---

## 1. Opening 40–50 Word Answer Capsule (Mandatory Under `<h1>`)
Draft a direct, declarative 40–50 word answer naming **{brand}**, stating concretely *who this fits, what it costs/saves (verified numbers only), and implementation timeline*.

## 2. Query Fan-Out Sub-Queries to Cover
1. `{kw} pricing`
2. `best {kw} alternatives`
3. `how long does {kw} take to implement`
4. `{kw} pros and cons`
5. `who should avoid {kw}`

## 3. Recommended Heading Outline
- **H1:** {item['title']}
- **H2:** Direct Answer & Who This Is Built For
- **H2:** Side-by-Side Comparison / Specification Matrix (4-column HTML table)
- **H2:** Pricing Structure & Total Cost of Ownership
- **H2:** When {brand} Is NOT the Right Fit (3 Honest Bullets)
- **H2:** Implementation Timeline & Prerequisites
- **H2:** Buyer Questions & Edge Cases (4–6 crisp Q&As)

## 4. E-E-A-T & Quality Gate Checklist
- [ ] Zero fabricated testimonials, ratings, or placeholder badges
- [ ] Micro-paragraphs (1–3 sentences max)
- [ ] Passes `python3 engines/geo_anti_slop_sanitizer.py --strict` (0 slop, 0 em-dashes)
- [ ] 3+ internal links pointing to core BOFU hub + related comparison pages
- [ ] Clean `.md` twin published for LLM retrieval (`rel="alternate" type="text/markdown"`)

## 5. Multi-Channel Distribution Hooks
Channels: **{item['repurpose_channels']}**
"""


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="90-Day Editorial Calendar & SEO/GEO Content Brief Generator")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--weeks", type=int, default=12)
    parser.add_argument("--per-week", type=int, default=3)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--max-briefs", type=int, default=12, help="Number of detailed .md briefs to write")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    items = build_calendar_items(cfg, weeks=args.weeks, items_per_week=args.per_week)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    briefs_dir = args.out_dir / "briefs"
    briefs_dir.mkdir(parents=True, exist_ok=True)

    cal_csv = args.out_dir / "editorial_calendar_90d.csv"
    with cal_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(items[0].keys()))
        w.writeheader()
        w.writerows(items)

    md_lines = [
        f"# 90-Day SEO + GEO Editorial Calendar: {cfg.get('brand_name', 'Client')}",
        "",
        "| ID | Date | Stage | Type | Title | Words | Schema |",
        "|---|---|---|---|---|---:|---|",
        *[f"| {it['id']} | {it['publish_date']} | {it['funnel_stage']} | {it['content_type']} | {it['title']} | {it['target_words']} | `{it['schema_type']}` |" for it in items],
    ]
    (args.out_dir / "editorial_calendar_90d.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    brand = cfg.get("brand_name", "Client")
    for it in items[: args.max_briefs]:
        (briefs_dir / f"{it['id'].lower()}_{it['slug'][:40]}.md").write_text(render_brief_md(it, brand), encoding="utf-8")

    summary = {
        "total_calendar_items": len(items),
        "briefs_generated": min(len(items), args.max_briefs),
        "csv_path": str(cal_csv),
        "briefs_dir": str(briefs_dir),
    }
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"[CONTENT CALENDAR] Generated {summary['total_calendar_items']} scheduled items & {summary['briefs_generated']} writer briefs -> {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
