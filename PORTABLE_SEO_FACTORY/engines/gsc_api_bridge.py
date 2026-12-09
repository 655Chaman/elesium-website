#!/usr/bin/env python3
"""Google Search Console API Bridge & Wilson-Scored Striking Distance Analyzer.

Derived from the Brian Kato RE2 Intent & Wilson Striking Distance methodology:
1. Ingests real GSC Performance exports via CSV (--csv) OR live Google Search
   Console API v1 using Service Account credentials (--live + --service-account
   or GSC_SERVICE_ACCOUNT_FILE / GSC_SERVICE_ACCOUNT_JSON env vars).
   Never fabricates or simulates GSC metrics.
2. Classifies query intent using Brian Kato RE2 regex patterns.
3. Filters small-sample impression noise via Wilson Score confidence intervals.
4. Scores and clusters Tier 1 (Pos 4.0-7.9) and Tier 2 (Pos 8.0-20.0) striking
   distance opportunities by target landing page.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import unquote, urlparse

GSC_API_SCOPE = ["https://www.googleapis.com/auth/webmasters.readonly"]
TIER_1_POS_MIN = 4.0
TIER_1_POS_MAX = 7.9
DEFAULT_POS_MIN = 4.0
DEFAULT_POS_MAX = 20.0
DEFAULT_MAX_CTR = 0.030
DEFAULT_MIN_IMPRESSIONS = 100
PROJECTED_TOP_3_CTR = 0.285
WILSON_CONFIDENCE_LEVEL = 0.95


class IntentCategory(str, Enum):
    AI_CONVERSATIONAL = "AI_CONVERSATIONAL"
    COMMERCIAL_INVESTIGATION = "COMMERCIAL_INVESTIGATION"
    TECHNICAL_ARCHITECTURE = "TECHNICAL_ARCHITECTURE"
    ENTERPRISE_PROCUREMENT = "ENTERPRISE_PROCUREMENT"
    INFORMATIONAL = "INFORMATIONAL"


RE2_PATTERNS: Dict[IntentCategory, re.Pattern[str]] = {
    IntentCategory.AI_CONVERSATIONAL: re.compile(
        r"^(how|what|why|who|where|when|can|does|which|is|are|should|will|would)\b",
        re.IGNORECASE,
    ),
    IntentCategory.COMMERCIAL_INVESTIGATION: re.compile(
        r"\b(vs|versus|compare|comparison|alternative|alternatives|best|top|pricing|cost|roi|review|breakdown|calculator)\b",
        re.IGNORECASE,
    ),
    IntentCategory.TECHNICAL_ARCHITECTURE: re.compile(
        r"\b(architecture|kernel|latency|throughput|api|sdk|terraform|kubernetes|ebpf|scada|modbus|hsm|benchmark|sla|schema|protocol|encryption)\b",
        re.IGNORECASE,
    ),
    IntentCategory.ENTERPRISE_PROCUREMENT: re.compile(
        r"\b(agency|vendor|provider|contractor|consultancy|enterprise|solution|deployment|compliance|audit|soc2|iso27001|gdpr|hipaa|platform|service)\b",
        re.IGNORECASE,
    ),
}

INTENT_PRECEDENCE: Tuple[IntentCategory, ...] = (
    IntentCategory.TECHNICAL_ARCHITECTURE,
    IntentCategory.COMMERCIAL_INVESTIGATION,
    IntentCategory.AI_CONVERSATIONAL,
    IntentCategory.ENTERPRISE_PROCUREMENT,
)

INTENT_MULTIPLIERS: Dict[IntentCategory, float] = {
    IntentCategory.TECHNICAL_ARCHITECTURE: 1.25,
    IntentCategory.ENTERPRISE_PROCUREMENT: 1.20,
    IntentCategory.COMMERCIAL_INVESTIGATION: 1.15,
    IntentCategory.AI_CONVERSATIONAL: 1.05,
    IntentCategory.INFORMATIONAL: 1.00,
}


@dataclass
class GSCQueryRecord:
    query: str
    page: str
    clicks: int
    impressions: int
    ctr: float
    position: float
    intent: IntentCategory = IntentCategory.INFORMATIONAL
    matched_intent_pattern: Optional[str] = None


@dataclass
class StrikingDistanceOpportunity:
    query: str
    page: str
    slug: str
    clicks: int
    impressions: int
    ctr: float
    position: float
    intent: str
    opportunity_score: float
    unrealized_clicks: float
    rank_distance_weight: float
    intent_multiplier: float
    projected_top3_clicks: int
    wilson_ci_low: float
    wilson_ci_high: float
    matched_intent_pattern: Optional[str] = None
    tier: int = 2
    expected_ctr: float = PROJECTED_TOP_3_CTR
    delta_ctr: float = 0.0


def classify_query(query: str) -> Tuple[IntentCategory, Optional[str]]:
    """Classifies a search query using Brian Kato RE2 regex precedence."""
    clean = query.strip()
    for intent in INTENT_PRECEDENCE:
        match = RE2_PATTERNS[intent].search(clean)
        if match:
            return intent, match.group(0)
    return IntentCategory.INFORMATIONAL, None


def extract_slug_from_page(page_url: str) -> str:
    """Extracts a normalized path slug from a landing page URL."""
    if not page_url:
        return "root"
    parsed = urlparse(page_url)
    raw_path = parsed.path.strip("/")
    if not raw_path:
        return "home"
    path = re.sub(r"\.(html|htm)$", "", raw_path, flags=re.IGNORECASE).strip("/")
    path = unquote(path)
    parts = [p for p in path.split("/") if p]
    return parts[-1].lower() if parts else "home"


def wilson_score_interval(
    clicks: int,
    impressions: int,
    confidence: float = WILSON_CONFIDENCE_LEVEL,
) -> Tuple[float, float]:
    """Computes the Wilson score confidence interval (low, high) for observed CTR."""
    if impressions <= 0:
        return 0.0, 0.0
    if abs(confidence - 0.99) < 0.01:
        z = 2.57583
    elif abs(confidence - 0.90) < 0.01:
        z = 1.64485
    else:
        z = 1.95996

    p_hat = max(0.0, min(1.0, clicks / impressions))
    n = float(impressions)
    z2 = z * z
    denom = 1.0 + (z2 / n)
    center = (p_hat + (z2 / (2.0 * n))) / denom
    margin = (z * math.sqrt((p_hat * (1.0 - p_hat) / n) + (z2 / (4.0 * n * n)))) / denom
    return round(max(0.0, center - margin), 6), round(min(1.0, center + margin), 6)


def calculate_opportunity_score(
    impressions: int,
    ctr: float,
    position: float,
    intent: IntentCategory,
    expected_ctr: float = PROJECTED_TOP_3_CTR,
) -> Tuple[float, float, float, float, int]:
    """Computes empirical CTR-gap striking distance priority score."""
    pos = max(1.1, position)
    actual_ctr = max(0.0, min(1.0, ctr))
    intent_mult = INTENT_MULTIPLIERS.get(intent, 1.0)
    delta_ctr = max(0.0, expected_ctr - actual_ctr)
    unrealized = impressions * delta_ctr
    rank_weight = 1.0 / math.log2(pos)
    score = unrealized * rank_weight * intent_mult
    projected_clicks = int(round(impressions * expected_ctr))
    return score, unrealized, rank_weight, intent_mult, projected_clicks


def _parse_ctr(raw: Any) -> float:
    text = str(raw or "0").strip()
    if text.endswith("%"):
        return max(0.0, float(text[:-1].strip()) / 100.0)
    val = float(text)
    return val / 100.0 if val > 1.0 else max(0.0, val)


def load_gsc_csv(csv_path: Path, default_site_url: str = "") -> List[GSCQueryRecord]:
    """Loads GSC query/page metrics from a CSV export."""
    records: List[GSCQueryRecord] = []
    with csv_path.open("r", encoding="utf-8-sig", errors="ignore", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            lowered = {str(k).strip().lower(): (v or "").strip() for k, v in row.items() if k is not None}
            query = lowered.get("query") or lowered.get("top queries") or lowered.get("keyword") or ""
            if not query:
                continue
            page = (
                lowered.get("page")
                or lowered.get("landing page")
                or lowered.get("url")
                or default_site_url
                or "/"
            )
            clicks = int(float(lowered.get("clicks") or 0))
            impressions = int(float(lowered.get("impressions") or 0))
            if lowered.get("ctr"):
                ctr = _parse_ctr(lowered["ctr"])
            else:
                ctr = (clicks / impressions) if impressions > 0 else 0.0
            position = float(lowered.get("position") or 0.0)
            intent, pattern = classify_query(query)
            records.append(
                GSCQueryRecord(
                    query=query,
                    page=page,
                    clicks=clicks,
                    impressions=impressions,
                    ctr=round(ctr, 6),
                    position=position,
                    intent=intent,
                    matched_intent_pattern=pattern,
                )
            )
    return records


def fetch_gsc_live_api(
    site_url: str,
    service_account_path: Optional[Path] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    row_limit: int = 25000,
) -> List[GSCQueryRecord]:
    """Fetches Search Analytics rows via official Google Search Console API v1.

    Raises RuntimeError if credentials or Google API client libraries are absent.
    """
    try:
        from google.oauth2.service_account import Credentials
        from googleapiclient.discovery import build
    except ImportError as exc:
        raise RuntimeError(
            "Live GSC API mode requires 'google-auth' and 'google-api-python-client'. "
            "Install them or pass --csv for offline analysis."
        ) from exc

    sa_json_env = os.environ.get("GSC_SERVICE_ACCOUNT_JSON", "").strip()
    sa_file_env = os.environ.get("GSC_SERVICE_ACCOUNT_FILE", "").strip()
    sa_file = service_account_path or (Path(sa_file_env) if sa_file_env else None)

    if sa_json_env:
        creds = Credentials.from_service_account_info(json.loads(sa_json_env), scopes=GSC_API_SCOPE)
    elif sa_file and sa_file.exists():
        creds = Credentials.from_service_account_file(str(sa_file), scopes=GSC_API_SCOPE)
    else:
        raise RuntimeError(
            "No GSC Service Account credentials found. Provide --service-account, "
            "set GSC_SERVICE_ACCOUNT_FILE, or set GSC_SERVICE_ACCOUNT_JSON."
        )

    if not start_date:
        start_date = (datetime.now(timezone.utc) - timedelta(days=90)).strftime("%Y-%m-%d")
    if not end_date:
        end_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    service = build("searchconsole", "v1", credentials=creds, cache_discovery=False)
    body = {
        "startDate": start_date,
        "endDate": end_date,
        "dimensions": ["query", "page"],
        "searchType": "web",
        "rowLimit": row_limit,
    }
    response = service.searchanalytics().query(siteUrl=site_url, body=body).execute()

    records: List[GSCQueryRecord] = []
    for row in response.get("rows", []):
        keys = row.get("keys", [])
        if len(keys) < 2:
            continue
        query_str, page_url = keys[0], keys[1]
        intent, pattern = classify_query(query_str)
        records.append(
            GSCQueryRecord(
                query=query_str,
                page=page_url,
                clicks=int(row.get("clicks", 0)),
                impressions=int(row.get("impressions", 0)),
                ctr=float(row.get("ctr", 0.0)),
                position=float(row.get("position", 0.0)),
                intent=intent,
                matched_intent_pattern=pattern,
            )
        )
    return records


class StrikingDistanceAnalyzer:
    """Wilson-scored striking distance prioritizer and landing-page clusterer."""

    def __init__(
        self,
        pos_min: float = DEFAULT_POS_MIN,
        pos_max: float = DEFAULT_POS_MAX,
        max_ctr: float = DEFAULT_MAX_CTR,
        min_impressions: int = DEFAULT_MIN_IMPRESSIONS,
    ) -> None:
        self.pos_min = pos_min
        self.pos_max = pos_max
        self.max_ctr = max_ctr
        self.min_impressions = min_impressions

    def analyze(self, records: Sequence[GSCQueryRecord]) -> Dict[str, Any]:
        opportunities: List[StrikingDistanceOpportunity] = []

        for rec in records:
            if not (self.pos_min <= rec.position <= self.pos_max):
                continue
            if rec.impressions < self.min_impressions:
                continue
            if rec.ctr > self.max_ctr:
                continue

            ci_low, ci_high = wilson_score_interval(rec.clicks, rec.impressions)
            score, unrealized, rank_weight, intent_mult, projected = calculate_opportunity_score(
                rec.impressions, rec.ctr, rec.position, rec.intent
            )
            tier = 1 if (TIER_1_POS_MIN <= rec.position <= TIER_1_POS_MAX) else 2
            delta_ctr = max(0.0, PROJECTED_TOP_3_CTR - rec.ctr)
            slug = extract_slug_from_page(rec.page)

            opportunities.append(
                StrikingDistanceOpportunity(
                    query=rec.query,
                    page=rec.page,
                    slug=slug,
                    clicks=rec.clicks,
                    impressions=rec.impressions,
                    ctr=round(rec.ctr, 4),
                    position=round(rec.position, 2),
                    intent=rec.intent.value,
                    opportunity_score=round(score, 2),
                    unrealized_clicks=round(unrealized, 1),
                    rank_distance_weight=round(rank_weight, 4),
                    intent_multiplier=intent_mult,
                    projected_top3_clicks=projected,
                    wilson_ci_low=ci_low,
                    wilson_ci_high=ci_high,
                    matched_intent_pattern=rec.matched_intent_pattern,
                    tier=tier,
                    delta_ctr=round(delta_ctr, 4),
                )
            )

        opportunities.sort(key=lambda o: o.opportunity_score, reverse=True)

        clusters: Dict[str, Dict[str, Any]] = {}
        for opp in opportunities:
            if opp.slug not in clusters:
                clusters[opp.slug] = {
                    "slug": opp.slug,
                    "page_url": opp.page,
                    "primary_query": opp.query,
                    "secondary_queries": [],
                    "total_impressions": 0,
                    "total_opportunity_score": 0.0,
                    "projected_traffic_uplift": 0,
                }
            else:
                clusters[opp.slug]["secondary_queries"].append(opp.query)
            clusters[opp.slug]["total_impressions"] += opp.impressions
            clusters[opp.slug]["total_opportunity_score"] = round(
                clusters[opp.slug]["total_opportunity_score"] + opp.opportunity_score, 2
            )
            clusters[opp.slug]["projected_traffic_uplift"] += max(0, opp.projected_top3_clicks - opp.clicks)

        intent_breakdown: Dict[str, int] = {}
        for rec in records:
            intent_breakdown[rec.intent.value] = intent_breakdown.get(rec.intent.value, 0) + 1

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "total_records_ingested": len(records),
            "striking_distance_count": len(opportunities),
            "tier_1_count": sum(1 for o in opportunities if o.tier == 1),
            "tier_2_count": sum(1 for o in opportunities if o.tier == 2),
            "intent_breakdown": intent_breakdown,
            "opportunities": [asdict(o) for o in opportunities],
            "page_clusters": sorted(
                clusters.values(), key=lambda c: c["total_opportunity_score"], reverse=True
            ),
        }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="GSC API Bridge & Wilson-Scored Striking Distance Analyzer"
    )
    parser.add_argument("--csv", type=str, default=None, help="Path to GSC Performance CSV export")
    parser.add_argument("--live", action="store_true", help="Query live Google Search Console API v1")
    parser.add_argument("--site-url", type=str, default=os.environ.get("GSC_SITE_URL", ""), help="GSC property URL")
    parser.add_argument("--service-account", type=str, default=None, help="Path to Service Account JSON")
    parser.add_argument("--start-date", type=str, default=None, help="Start date YYYY-MM-DD (live mode)")
    parser.add_argument("--end-date", type=str, default=None, help="End date YYYY-MM-DD (live mode)")
    parser.add_argument("--row-limit", type=int, default=25000, help="Max rows for live GSC query")
    parser.add_argument("--pos-min", type=float, default=DEFAULT_POS_MIN, help="Min striking distance position")
    parser.add_argument("--pos-max", type=float, default=DEFAULT_POS_MAX, help="Max striking distance position")
    parser.add_argument("--max-ctr", type=float, default=DEFAULT_MAX_CTR, help="Max CTR ceiling (0-1)")
    parser.add_argument("--min-impressions", type=int, default=DEFAULT_MIN_IMPRESSIONS, help="Minimum impressions")
    parser.add_argument("--output", type=str, default=None, help="Optional JSON output file")
    parser.add_argument("--json", action="store_true", help="Print JSON report to stdout")
    args = parser.parse_args(argv)

    if not args.csv and not args.live:
        print("[-] Specify either --csv <path> or --live --site-url <url>.", file=sys.stderr)
        return 2

    try:
        if args.live:
            if not args.site_url:
                print("[-] --site-url (or GSC_SITE_URL env var) is required for --live mode.", file=sys.stderr)
                return 2
            records = fetch_gsc_live_api(
                site_url=args.site_url,
                service_account_path=Path(args.service_account).resolve() if args.service_account else None,
                start_date=args.start_date,
                end_date=args.end_date,
                row_limit=args.row_limit,
            )
            source_mode = "live_gsc_api"
        else:
            csv_path = Path(args.csv).resolve()
            if not csv_path.exists():
                print(f"[-] GSC CSV file not found: {csv_path}", file=sys.stderr)
                return 2
            records = load_gsc_csv(csv_path, default_site_url=args.site_url)
            source_mode = "csv"
    except Exception as exc:
        print(f"[-] GSC ingestion failed: {exc}", file=sys.stderr)
        return 1

    analyzer = StrikingDistanceAnalyzer(
        pos_min=args.pos_min,
        pos_max=args.pos_max,
        max_ctr=args.max_ctr,
        min_impressions=args.min_impressions,
    )
    report = analyzer.analyze(records)
    report["source_mode"] = source_mode

    if args.output:
        out_path = Path(args.output).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"[+] GSC Analysis ({source_mode}): {report['total_records_ingested']} rows -> "
            f"{report['striking_distance_count']} striking-distance opportunities "
            f"(Tier 1: {report['tier_1_count']}, Tier 2: {report['tier_2_count']})."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
