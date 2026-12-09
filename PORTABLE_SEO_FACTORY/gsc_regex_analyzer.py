#!/usr/bin/env python3
"""
gsc_regex_analyzer.py — Standalone GSC RE2 Telemetry & AI Overview Analyzer
Processes Google Search Console exported CSV files (Queries.csv, Pages.csv),
executes Brian Kato's Master Buyer/Intent RE2 regex intelligence suite, and
outputs an executive Markdown report with config-driven prescriptive capsules.

Usage:
    python3 gsc_regex_analyzer.py Queries.csv
    python3 gsc_regex_analyzer.py --queries Queries.csv --brand "Acme Systems"
    python3 gsc_regex_analyzer.py --generate-sample
    python3 gsc_regex_analyzer.py sample_gsc_queries.csv --out GSC_REPORT.md
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
MAGENTA = "\033[95m"
WHITE = "\033[97m"

BASE_DIR = Path(__file__).parent.resolve()
DEFAULT_CONFIG = BASE_DIR / "project_config.json"

# Brian Kato's Master Buyer/Intent & AI Overview RE2 Regex Library
MASTER_BUYER_INTENT_PATTERN = (
    r"(?i)\b("
    r"buy|order|purchase|price|pricing|cost|fee|fees|rates|quote|estimate|retainer|"
    r"demo|trial|pilot|poc|proof of concept|audit|assessment|hire|contract|"
    r"agency|agencies|company|companies|firm|firms|service|services|vendor|vendors|provider|providers|"
    r"consultant|consulting|advisory|specialist|architect|"
    r"vs|versus|compare|comparison|compared to|alternative|alternatives|difference between|review|reviews|"
    r"near me|how to|api|sdk|integration|migrate|switch from|"
    r"rfp|rfq|tender|sow|sla|enterprise|solution|solutions|software|platform|tool|calculator|estimator"
    r")\b"
)

RE2_PATTERNS = {
    "MASTER_BUYER_INTENT": re.compile(MASTER_BUYER_INTENT_PATTERN),
    "AI_OVERVIEW_TRIGGERS": re.compile(
        r"(?i)^(what|how|why|when|where|who|is|can|does|which|best|vs|compare|alternative|meaning of|guide to|difference between)\b"
    ),
    "COMMERCIAL_BOFU": re.compile(
        r"(?i)\b(buy|order|price|pricing|cost|quote|demo|trial|pilot|audit|hire|agency|agencies|company|companies|service|services|consultant|consulting|vendor|vendors|provider|providers|sla|rfp|rfq|solution|solutions)\b"
    ),
    "LOCAL_GEO_INTENT": re.compile(
        r"(?i)\b(near me|in my area|(in|near|at)\s+[a-z][a-z\s]{2,25})\b"
    ),
    "PROBLEM_STATE": re.compile(
        r"(?i)\b(too expensive|too slow|latency spike|memory leak|timeout|crash|fix|error|failing|broken|bottleneck|downtime)\b"
    ),
    "COMPARISON_SYNTAX": re.compile(
        r"(?i)\b(vs|versus|alternative to|alternatives to|compared to|difference between|pros and cons)\b"
    ),
    "TECHNICAL_API_INTENT": re.compile(
        r"(?i)\b(api|sdk|webhook|cli|terraform|docker|kubernetes|schema|integration|documentation|docs)\b"
    ),
    "FRESHNESS_YEAR": re.compile(r"(?i)\b(2025|2026|2027|roadmap|trends|latest)\b"),
}


def clean_number(val):
    """Parses numeric strings from GSC CSV exports (handles commas, percentages)."""
    if val is None:
        return 0.0
    val_str = str(val).strip().replace(",", "")
    if val_str.endswith("%"):
        try:
            return float(val_str.rstrip("%"))
        except ValueError:
            return 0.0
    try:
        return float(val_str)
    except ValueError:
        return 0.0


def load_project_context(config_path: Path = DEFAULT_CONFIG, explicit_brand: str | None = None) -> dict:
    cfg = {}
    if config_path.exists():
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
        except Exception:
            cfg = {}
    if explicit_brand:
        cfg["brand_name"] = explicit_brand
    elif not cfg.get("brand_name"):
        cfg["brand_name"] = "Acme Systems"
    if not cfg.get("primary_industry"):
        cfg["primary_industry"] = "Enterprise Software"
    if not cfg.get("core_capabilities") and not cfg.get("its_toasted_capabilities"):
        cfg["core_capabilities"] = [
            "deterministic workflow execution with automated checkpoint recovery",
            "private VPC isolation with zero external data egress",
        ]
    return cfg


def parse_gsc_csv(file_path):
    """Parses Google Search Console CSV exports across standard header variants."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    raw_bytes = path.read_bytes()[:2048]
    encoding = "utf-8-sig" if raw_bytes.startswith(b"\xef\xbb\xbf") else "utf-8"

    rows = []
    with open(path, "r", encoding=encoding, errors="replace") as f:
        reader = csv.reader(f)
        headers = []
        for row in reader:
            if not row or not any(row):
                continue
            row_lower = [c.strip().lower() for c in row]
            if any(k in row_lower for k in ["top queries", "query", "queries", "pages", "top pages", "page"]):
                headers = row_lower
                break

        if not headers:
            f.seek(0)
            reader = csv.reader(f)
            headers = [c.strip().lower() for c in next(reader, [])]

        col_query = col_page = col_clicks = col_impr = col_ctr = col_pos = -1
        for idx, h in enumerate(headers):
            if h in ["top queries", "query", "queries", "keyword", "keywords"]:
                col_query = idx
            elif h in ["top pages", "page", "pages", "url"]:
                col_page = idx
            elif "click" in h:
                col_clicks = idx
            elif "impression" in h:
                col_impr = idx
            elif "ctr" in h:
                col_ctr = idx
            elif "position" in h:
                col_pos = idx

        for row in reader:
            if not row or len(row) <= max(0, col_query):
                continue
            query = row[col_query].strip() if col_query != -1 and len(row) > col_query else ""
            page = row[col_page].strip() if col_page != -1 and len(row) > col_page else ""
            clicks = int(clean_number(row[col_clicks])) if col_clicks != -1 and len(row) > col_clicks else 0
            impressions = int(clean_number(row[col_impr])) if col_impr != -1 and len(row) > col_impr else 0
            ctr = clean_number(row[col_ctr]) if col_ctr != -1 and len(row) > col_ctr else 0.0
            pos = clean_number(row[col_pos]) if col_pos != -1 and len(row) > col_pos else 0.0

            if query or page:
                rows.append({
                    "query": query,
                    "page": page,
                    "clicks": clicks,
                    "impressions": impressions,
                    "ctr": ctr,
                    "position": round(pos, 1),
                })

    return rows


def generate_sample_gsc_csv(out_path="sample_gsc_queries.csv", brand_name="Acme Systems"):
    """Generates a neutral, realistic B2B Google Search Console dataset for benchmarking."""
    brand_slug = brand_name.lower()
    sample_data = [
        ("Top queries", "Clicks", "Impressions", "CTR", "Position"),
        ("what is deterministic workflow orchestration", 4, 3850, "0.1%", 1.4),
        ("how does automated state checkpointing work", 8, 2400, "0.3%", 2.1),
        (brand_slug, 420, 680, "61.8%", 1.0),
        (f"{brand_slug} reviews", 85, 140, "60.7%", 1.0),
        ("enterprise workflow automation vendor near me", 18, 920, "2.0%", 5.4),
        ("sub 200ms transaction ledger reconciliation api", 2, 1150, "0.2%", 1.8),
        ("best workflow orchestration platform 2026", 14, 2100, "0.7%", 4.2),
        ("why is my background job queue timing out in production", 0, 890, "0.0%", 6.1),
        ("private vpc automation software pricing", 22, 780, "2.8%", 4.8),
        ("how to reduce cloud egress and api costs", 3, 1450, "0.2%", 2.9),
        (f"{brand_slug} vs legacy rpa comparison", 45, 320, "14.1%", 2.2),
        ("hire enterprise systems integration consultant", 12, 450, "2.7%", 7.3),
        ("buy automated compliance audit software", 9, 620, "1.5%", 5.9),
        ("difference between cron jobs and state machines", 1, 1680, "0.1%", 2.4),
        (f"is {brand_slug} soc2 compliant", 28, 95, "29.5%", 1.0),
        ("enterprise integration middleware alternative", 6, 850, "0.7%", 3.8),
        ("how to deploy air gapped private cloud runner", 2, 1340, "0.1%", 2.6),
        ("compare workflow automation pricing tiers", 15, 690, "2.2%", 6.5),
        ("latency spike in distributed worker queue", 0, 720, "0.0%", 7.8),
    ]

    out_p = Path(out_path)
    with open(out_p, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(sample_data)
    print(f"Generated sample GSC dataset with {len(sample_data) - 1} queries at: {out_p.resolve()}")
    return out_p


class GSCRegexAnalyzer:
    def __init__(self, brand_name="Acme Systems", config=None):
        self.config = config or load_project_context(explicit_brand=brand_name)
        self.brand_name = brand_name or self.config.get("brand_name", "Acme Systems")
        self.brand_regex = re.compile(rf"(?i)\b{re.escape(self.brand_name)}\b")

    def analyze(self, rows):
        total_queries = len(rows)
        total_clicks = sum(r["clicks"] for r in rows)
        total_impressions = sum(r["impressions"] for r in rows)
        overall_ctr = (total_clicks / total_impressions * 100) if total_impressions > 0 else 0.0

        brand_rows = []
        non_brand_rows = []
        master_buyer_intent = []
        ai_overview_targets = []
        striking_distance = []
        bofu_commercial = []
        problem_state_queries = []
        quadrant_1 = []
        quadrant_2 = []
        quadrant_3 = []
        quadrant_4 = []

        for r in rows:
            q = r["query"]
            impr = r["impressions"]
            ctr = r["ctr"]
            pos = r["position"]

            if self.brand_regex.search(q):
                brand_rows.append(r)
            else:
                non_brand_rows.append(r)

            if impr >= 500 and pos <= 3.5 and ctr < 3.0:
                quadrant_1.append(r)
            elif impr >= 200 and 4.0 <= pos <= 10.9:
                quadrant_2.append(r)
            elif pos <= 3.5 and ctr >= 8.0:
                quadrant_3.append(r)
            elif pos > 20 and ctr == 0.0:
                quadrant_4.append(r)

            if RE2_PATTERNS["MASTER_BUYER_INTENT"].search(q):
                master_buyer_intent.append(r)
            if RE2_PATTERNS["AI_OVERVIEW_TRIGGERS"].search(q):
                ai_overview_targets.append(r)
            if 4.0 <= pos <= 10.9 and impr >= 100:
                striking_distance.append(r)
            if RE2_PATTERNS["COMMERCIAL_BOFU"].search(q):
                bofu_commercial.append(r)
            if RE2_PATTERNS["PROBLEM_STATE"].search(q):
                problem_state_queries.append(r)

        return {
            "summary": {
                "total_queries": total_queries,
                "total_clicks": total_clicks,
                "total_impressions": total_impressions,
                "overall_ctr": round(overall_ctr, 2),
            },
            "brand_split": self._calc_split(brand_rows, non_brand_rows),
            "master_buyer_intent": sorted(master_buyer_intent, key=lambda x: x["impressions"], reverse=True),
            "ai_overview_targets": sorted(ai_overview_targets, key=lambda x: x["impressions"], reverse=True),
            "striking_distance": sorted(striking_distance, key=lambda x: x["impressions"], reverse=True),
            "bofu_commercial": sorted(bofu_commercial, key=lambda x: x["clicks"], reverse=True),
            "problem_state": sorted(problem_state_queries, key=lambda x: x["impressions"], reverse=True),
            "quadrants": {
                "q1_ai_takeover": sorted(quadrant_1, key=lambda x: x["impressions"], reverse=True),
                "q2_striking": sorted(quadrant_2, key=lambda x: x["impressions"], reverse=True),
                "q3_cash_machine": sorted(quadrant_3, key=lambda x: x["clicks"], reverse=True),
                "q4_neglected": quadrant_4,
            },
        }

    def _calc_split(self, brand_rows, non_brand_rows):
        b_clicks = sum(r["clicks"] for r in brand_rows)
        b_impr = sum(r["impressions"] for r in brand_rows)
        b_ctr = (b_clicks / b_impr * 100) if b_impr > 0 else 0.0
        b_pos = sum(r["position"] for r in brand_rows) / len(brand_rows) if brand_rows else 0.0

        nb_clicks = sum(r["clicks"] for r in non_brand_rows)
        nb_impr = sum(r["impressions"] for r in non_brand_rows)
        nb_ctr = (nb_clicks / nb_impr * 100) if nb_impr > 0 else 0.0
        nb_pos = sum(r["position"] for r in non_brand_rows) / len(non_brand_rows) if non_brand_rows else 0.0

        return {
            "brand": {
                "count": len(brand_rows),
                "clicks": b_clicks,
                "impressions": b_impr,
                "ctr": round(b_ctr, 1),
                "avg_pos": round(b_pos, 1),
            },
            "non_brand": {
                "count": len(non_brand_rows),
                "clicks": nb_clicks,
                "impressions": nb_impr,
                "ctr": round(nb_ctr, 1),
                "avg_pos": round(nb_pos, 1),
            },
        }

    def generate_prescriptive_capsule(self, query):
        """Generates a config-driven 40-50 word prescriptive Answer Capsule for a target query."""
        clean_q = re.sub(r"^(what is|how does|why is|difference between)\s+", "", query, flags=re.I).strip("?")
        industry = self.config.get("primary_industry", "Enterprise Software").lower()
        caps = self.config.get("core_capabilities") or self.config.get("its_toasted_capabilities") or []
        primary_cap = caps[0].lower() if caps else "automated state verification and private VPC execution"
        secondary_cap = caps[1].lower() if len(caps) > 1 else "sub-200ms audit logging"

        capsule = (
            f"{self.brand_name} addresses {clean_q} for {industry} teams through {primary_cap}. "
            f"The platform enforces {secondary_cap}, eliminates manual bottlenecks, and deploys inside "
            f"isolated environments within 14 days with verifiable operational benchmarks and transparent pricing."
        )
        words = capsule.split()
        if len(words) > 50:
            capsule = " ".join(words[:47]).rstrip(",.;:") + "."
        return capsule

    def export_markdown_report(self, results, out_path="GSC_RE2_EXECUTIVE_ANALYSIS.md"):
        summ = results["summary"]
        bs = results["brand_split"]
        q1 = results["quadrants"]["q1_ai_takeover"]
        q2 = results["quadrants"]["q2_striking"]
        bofu = results["bofu_commercial"]
        buyer_intent = results["master_buyer_intent"]

        md = [
            "# GOOGLE SEARCH CONSOLE RE2 EXECUTIVE INTELLIGENCE REPORT",
            f"**Target Entity:** `{self.brand_name}` | **Analysis Timestamp:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`  ",
            f"**Total Analyzed Queries:** `{summ['total_queries']:,}` | **Total Clicks:** `{summ['total_clicks']:,}` | **Total Impressions:** `{summ['total_impressions']:,}`\n",
            "---\n",
            "## 1. Brand vs. Non-Brand Telemetry Split",
            "| Metric | Branded Queries | Non-Branded Queries | Total Combined |",
            "|---|---|---|---|",
            f"| **Distinct Queries** | {bs['brand']['count']} | {bs['non_brand']['count']} | {summ['total_queries']} |",
            f"| **Clicks Won** | {bs['brand']['clicks']} | {bs['non_brand']['clicks']} | {summ['total_clicks']} |",
            f"| **Search Impressions** | {bs['brand']['impressions']:,} | {bs['non_brand']['impressions']:,} | {summ['total_impressions']:,} |",
            f"| **Average CTR** | **{bs['brand']['ctr']}%** | {bs['non_brand']['ctr']}% | {summ['overall_ctr']}% |",
            f"| **Average Position** | **{bs['brand']['avg_pos']}** | {bs['non_brand']['avg_pos']} | - |\n",
            "## 2. AI Overview Zero-Click Opportunities (Quadrant 1)",
            "> **Diagnostic:** High impressions in Position 1-3 with CTR < 3%. Deploy a 40-50 word Answer Capsule directly under the matching question H2.",
            "| Query | Impressions | Clicks | CTR | Position | Required Action |",
            "|---|---|---|---|---|---|",
        ]
        for item in q1[:10]:
            md.append(f"| **{item['query']}** | {item['impressions']:,} | {item['clicks']} | {item['ctr']}% | {item['position']} | Inject 45-word Answer Capsule |")
        if not q1:
            md.append("| *No severe AI Overview zero-click anomalies detected.* | - | - | - | - | - |")
        md.append("")

        md.extend([
            "## 3. Striking Distance Keywords (Quadrant 2: Positions 4.0 - 10.9)",
            "> **Diagnostic:** High-intent queries on the lower half of Page 1. Internal link mesh reinforcement pushes these into the Top 3.",
            "| Query | Position | Impressions | Clicks | CTR | Priority Score |",
            "|---|---|---|---|---|---|",
        ])
        for item in q2[:10]:
            p_score = round((item["impressions"] / 100) * (11.0 - item["position"]), 1)
            md.append(f"| **{item['query']}** | **{item['position']}** | {item['impressions']:,} | {item['clicks']} | {item['ctr']}% | `{p_score}` |")
        if not q2:
            md.append("| *No striking distance keywords located in current dataset.* | - | - | - | - | - |")
        md.append("")

        md.extend([
            "## 4. Master Buyer-Intent & Commercial BOFU Queries",
            f"**Total Master Buyer-Intent Matches:** `{len(buyer_intent)}` queries\n",
            "| Query | Clicks | Impressions | CTR | Position | Intent Category |",
            "|---|---|---|---|---|---|",
        ])
        for item in (bofu or buyer_intent)[:10]:
            md.append(f"| **{item['query']}** | {item['clicks']} | {item['impressions']:,} | {item['ctr']}% | {item['position']} | High-Intent Commercial |")
        md.append("")

        md.append("## 5. Prescriptive Answer Capsules for Immediate Deployment")
        md.append("Deploy these 40-50 word capsules directly under the H2 matching the query:\n")
        sample_capsule_queries = [item["query"] for item in (q1 + results["ai_overview_targets"])[:4]]
        for q in sample_capsule_queries:
            cap = self.generate_prescriptive_capsule(q)
            words = len(cap.split())
            md.append(f"### Target Query: `{q}`")
            md.append(f"**Word Count:** {words} words (AEO Target: 40-50 words)")
            md.append(f"```markdown\n> {cap}\n```\n")

        md.append("---\n*Generated by Portable SEO Factory - GSC RE2 Intelligence Suite*")

        out_file = Path(out_path)
        out_file.write_text("\n".join(md), encoding="utf-8")
        print(f"\n[OK] Executive Markdown Report saved to: {CYAN}{out_file.resolve()}{RESET}")

    def print_terminal_summary(self, results):
        summ = results["summary"]
        bs = results["brand_split"]
        q1 = results["quadrants"]["q1_ai_takeover"]
        q2 = results["quadrants"]["q2_striking"]

        print(f"""
{CYAN}{BOLD}═══════════════════════════════════════════════════════════════════════════════
   GSC RE2 TELEMETRY RADAR SUMMARY
═══════════════════════════════════════════════════════════════════════════════{RESET}
  Total Queries Analyzed:   {summ['total_queries']}
  Total Impressions:        {summ['total_impressions']:,}
  Total Organic Clicks:     {summ['total_clicks']:,} ({summ['overall_ctr']}% overall CTR)
  Brand Query Share:        {bs['brand']['count']} queries ({bs['brand']['clicks']} clicks, {bs['brand']['ctr']}% CTR)
  Non-Brand Query Share:    {bs['non_brand']['count']} queries ({bs['non_brand']['clicks']} clicks, {bs['non_brand']['ctr']}% CTR)

{YELLOW}{BOLD}OPPORTUNITY RADAR:{RESET}
  AI Overview Zero-Click (Q1):   {MAGENTA}{len(q1)}{RESET} queries (High impressions, CTR < 3%)
  Striking Distance (Q2):        {GREEN}{len(q2)}{RESET} queries (Positions 4.0 - 10.9)
  Master Buyer-Intent Matches:   {CYAN}{len(results['master_buyer_intent'])}{RESET} high-intent queries
{DIM}═══════════════════════════════════════════════════════════════════════════════{RESET}
""")


def main():
    parser = argparse.ArgumentParser(
        description="GSC RE2 Telemetry & AI Overview Analyzer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input_file", nargs="?", help="Path to GSC Queries.csv")
    parser.add_argument("--queries", help="Explicit path to Queries.csv")
    parser.add_argument("--pages", help="Optional path to Pages.csv")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="Path to project_config.json")
    parser.add_argument("--brand", help="Target Brand Name (overrides project_config.json)")
    parser.add_argument("--out", default="GSC_RE2_EXECUTIVE_ANALYSIS.md", help="Output markdown report path")
    parser.add_argument("--json", help="Optional path to export raw JSON analysis")
    parser.add_argument("--generate-sample", action="store_true", help="Generate a neutral sample GSC CSV dataset")

    args = parser.parse_args()
    config = load_project_context(args.config, args.brand)
    brand_name = config["brand_name"]

    if args.generate_sample:
        out_sample = generate_sample_gsc_csv("sample_gsc_queries.csv", brand_name=brand_name)
        args.input_file = str(out_sample)

    target_file = args.queries or args.input_file
    if not target_file:
        print(f"{YELLOW}No input CSV provided. Generating and running on neutral benchmark sample...{RESET}")
        target_file = str(generate_sample_gsc_csv("sample_gsc_queries.csv", brand_name=brand_name))

    print(f"{CYAN}[*] Parsing GSC CSV Telemetry from: {target_file} for entity '{brand_name}'...{RESET}")
    rows = parse_gsc_csv(target_file)
    print(f"{GREEN}[+] Successfully parsed {len(rows)} query records.{RESET}")

    analyzer = GSCRegexAnalyzer(brand_name=brand_name, config=config)
    results = analyzer.analyze(rows)

    analyzer.print_terminal_summary(results)
    analyzer.export_markdown_report(results, out_path=args.out)

    if args.json:
        out_json = Path(args.json)
        out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(f"[OK] Exported raw JSON telemetry to: {out_json.resolve()}")


if __name__ == "__main__":
    main()
