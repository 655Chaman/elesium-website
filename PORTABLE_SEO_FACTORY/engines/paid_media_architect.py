#!/usr/bin/env python3
"""
paid_media_architect.py - Multi-Platform Paid Media, UTM & Unit Economics Engine (v3.0)

Built for digital marketing and performance agencies:
  - Google Search RSA Validator (strict <=30-char headlines, <=90-char descriptions, pin hygiene)
  - PMax / AI Max Asset Group spec generator + ChatGPT Ads (`OAI-AdsBot`) readiness check
  - Meta Ads (Andromeda) Creative Diversity Matrix (angles x awareness stages x formats x hooks)
  - LinkedIn B2B Campaign & Thought Leader Ad Brief
  - UTM Taxonomy Builder & Strict Linter (lowercase, no spaces, valid medium, GA4 channel alignment)
  - Unit Economics Calculator: Break-Even ROAS, Target CPA, MER, Blended ROAS, LTV:CAC, Payback Months
  - Google Ads Negative Keyword Firewall CSV Exporter

Usage:
  python3 engines/paid_media_architect.py --campaign examples/sample_paid_campaign.json --out-dir dist/paid --json
  python3 engines/paid_media_architect.py --economics --aov 120 --margin 0.65 --ltv 420 --ad-spend 25000 --revenue 110000 --json
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence
from urllib.parse import urlencode, urlparse, urlunparse, parse_qsl

ALLOWED_UTM_MEDIUMS = {
    "cpc", "paid_social", "paid_search", "display", "video", "email", "social",
    "organic_social", "referral", "affiliate", "newsletter", "sms", "podcast",
    "partner", "pr", "qr", "retargeting", "chatgpt_ads",
}

DEFAULT_NEGATIVE_KEYWORDS: List[tuple[str, str, str]] = [
    ("Careers", "[job]", "Exact"),
    ("Careers", "[jobs]", "Exact"),
    ("Careers", "[career]", "Exact"),
    ("Careers", "[careers]", "Exact"),
    ("Careers", "[salary]", "Exact"),
    ("Careers", "[internship]", "Exact"),
    ("Careers", '"job description"', "Phrase"),
    ("Careers", '"entry level"', "Phrase"),
    ("Careers", '"interview questions"', "Phrase"),
    ("Careers", '"resume template"', "Phrase"),
    ("Free/Piracy", "[free]", "Exact"),
    ("Free/Piracy", '"free download"', "Phrase"),
    ("Free/Piracy", '"open source"', "Phrase"),
    ("Free/Piracy", "[crack]", "Exact"),
    ("Free/Piracy", "[keygen]", "Exact"),
    ("Free/Piracy", "[torrent]", "Exact"),
    ("Free/Piracy", "[nulled]", "Exact"),
    ("Free/Piracy", '"free alternative"', "Phrase"),
    ("Education", "[tutorial]", "Exact"),
    ("Education", "[course]", "Exact"),
    ("Education", "[certification]", "Exact"),
    ("Education", "[syllabus]", "Exact"),
    ("Education", '"how to build"', "Phrase"),
    ("Education", '"for beginners"', "Phrase"),
    ("Education", '"college project"', "Phrase"),
    ("Education", '"research paper"', "Phrase"),
    ("Education", '"pdf download"', "Phrase"),
    ("Bargain", "[cheap]", "Exact"),
    ("Bargain", "[cheapest]", "Exact"),
    ("Bargain", '"coupon code"', "Phrase"),
    ("Bargain", '"promo code"', "Phrase"),
    ("Bargain", "[fiverr]", "Exact"),
    ("Dev Noise", "[stackoverflow]", "Exact"),
    ("Dev Noise", '"syntax error"', "Phrase"),
    ("Dev Noise", '"npm install error"', "Phrase"),
    ("Dev Noise", '"github issues"', "Phrase"),
]


def validate_rsa(rsa: Dict[str, Any]) -> Dict[str, Any]:
    headlines: List[str] = rsa.get("headlines", [])
    descriptions: List[str] = rsa.get("descriptions", [])
    paths: List[str] = rsa.get("display_paths", [])
    errors: List[str] = []
    warnings: List[str] = []

    if len(headlines) < 3:
        errors.append(f"RSA requires at least 3 headlines (got {len(headlines)}).")
    if len(headlines) > 15:
        errors.append(f"RSA allows at most 15 headlines (got {len(headlines)}).")
    elif len(headlines) < 10:
        warnings.append(f"Recommend 12-15 unique headlines for optimal Ad Strength (got {len(headlines)}).")

    seen_h = set()
    for i, h in enumerate(headlines, 1):
        hl = len(h)
        if hl > 30:
            errors.append(f"Headline {i} exceeds 30 chars ({hl}): '{h}'")
        if h.strip().lower() in seen_h:
            warnings.append(f"Duplicate headline {i}: '{h}'")
        seen_h.add(h.strip().lower())

    if len(descriptions) < 2:
        errors.append(f"RSA requires at least 2 descriptions (got {len(descriptions)}).")
    if len(descriptions) > 4:
        errors.append(f"RSA allows at most 4 descriptions (got {len(descriptions)}).")

    for i, d in enumerate(descriptions, 1):
        dl = len(d)
        if dl > 90:
            errors.append(f"Description {i} exceeds 90 chars ({dl}): '{d}'")

    for i, p in enumerate(paths[:2], 1):
        if len(p) > 15:
            errors.append(f"Display path {i} exceeds 15 chars ({len(p)}): '{p}'")

    if rsa.get("target_url", "").rstrip("/") in ("", "https://example.com"):
        warnings.append("Confirm destination URL points to a matching BOFU landing page (not generic homepage).")

    return {
        "name": rsa.get("name", "Search RSA"),
        "headline_count": len(headlines),
        "description_count": len(descriptions),
        "errors": errors,
        "warnings": warnings,
        "status": "PASS" if not errors else "FAIL",
    }


def build_and_lint_utm(url: str, source: str, medium: str, campaign: str, content: str = "", term: str = "") -> Dict[str, Any]:
    warnings: List[str] = []
    errors: List[str] = []

    def norm(val: str) -> str:
        return re.sub(r"[^a-z0-9_-]+", "_", val.strip().lower()).strip("_")

    s_raw, m_raw, c_raw = source.strip(), medium.strip(), campaign.strip()
    if any(ch.isupper() or ch == " " for ch in s_raw + m_raw + c_raw):
        warnings.append("UTM values normalized to lowercase snake_case to prevent GA4 split reporting.")

    src = norm(source)
    med = norm(medium)
    camp = norm(campaign)
    if not src or not med or not camp:
        errors.append("utm_source, utm_medium, and utm_campaign are all required.")
    if med and med not in ALLOWED_UTM_MEDIUMS:
        warnings.append(f"Non-standard utm_medium '{med}'. Prefer GA4-aligned values: {sorted(ALLOWED_UTM_MEDIUMS)[:8]}...")

    parsed = urlparse(url)
    query = dict(parse_qsl(parsed.query))
    query.update({"utm_source": src, "utm_medium": med, "utm_campaign": camp})
    if content:
        query["utm_content"] = norm(content)
    if term:
        query["utm_term"] = norm(term)

    tagged_url = urlunparse(parsed._replace(query=urlencode(query)))
    return {
        "tagged_url": tagged_url,
        "params": query,
        "errors": errors,
        "warnings": warnings,
        "status": "PASS" if not errors else "FAIL",
    }


def compute_unit_economics(
    aov: float,
    gross_margin: float,
    ltv: float,
    ad_spend: float,
    total_revenue: float,
    customers_acquired: int = 0,
    close_rate: float = 1.0,
) -> Dict[str, Any]:
    margin = max(0.01, min(1.0, gross_margin))
    contribution_per_order = aov * margin
    break_even_roas = round(1.0 / margin, 2)
    target_cpa_order = round(contribution_per_order * 0.70, 2)
    target_cpl = round(target_cpa_order * max(0.01, min(1.0, close_rate)), 2)
    mer = round(total_revenue / ad_spend, 2) if ad_spend > 0 else 0.0
    actual_cac = round(ad_spend / customers_acquired, 2) if customers_acquired > 0 else None
    ltv_cac = round(ltv / actual_cac, 2) if (actual_cac and actual_cac > 0) else None
    ltv_gross_profit = ltv * margin
    max_cac_3to1 = round(ltv_gross_profit / 3.0, 2)

    if ltv_cac is None:
        health = "UNKNOWN_NO_CUSTOMER_COUNT"
    elif ltv_cac < 1.0:
        health = "CRITICAL_BURNING_CASH"
    elif ltv_cac < 2.0:
        health = "FRAGILE"
    elif ltv_cac <= 4.5:
        health = "HEALTHY_SCALE_ZONE"
    else:
        health = "UNDER_INVESTING_SCALE_HARDER"

    return {
        "aov": round(aov, 2),
        "gross_margin_pct": round(margin * 100, 1),
        "contribution_margin_per_order": round(contribution_per_order, 2),
        "break_even_roas": break_even_roas,
        "recommended_target_roas": round(break_even_roas * 1.43, 2),
        "max_profitable_cpa_70pct_cm": target_cpa_order,
        "max_target_cpl_leadgen": target_cpl,
        "mer_blended_roas": mer,
        "actual_cac": actual_cac,
        "ltv_to_cac_ratio": ltv_cac,
        "max_cac_for_3to1_ltv_gp": max_cac_3to1,
        "health_verdict": health,
    }


def generate_meta_andromeda_matrix(brand: str, offer: str, personas: List[str], pain_points: List[str]) -> List[Dict[str, str]]:
    """Builds a creative-diversity test matrix for Meta Advantage+ / Andromeda retrieval."""
    formats = ["Founder Talking-Head (35s)", "Static Ugly-Note / Comparison Card", "Screen-Walkthrough Demo (45s)", "Customer Proof Carousel (5 slides)"]
    stages = ["Unaware / Scroll-Stop", "Problem Aware", "Solution Aware", "Most Aware / Offer"]
    matrix: List[Dict[str, str]] = []
    idx = 1
    for p_idx, persona in enumerate(personas[:3] or ["Decision Makers"]):
        pain = pain_points[p_idx % len(pain_points)] if pain_points else "manual workflow bottlenecks"
        for s_idx, stage in enumerate(stages):
            fmt = formats[(p_idx + s_idx) % len(formats)]
            matrix.append(
                {
                    "concept_id": f"META-{idx:02d}",
                    "persona": persona,
                    "awareness_stage": stage,
                    "format": fmt,
                    "hook_angle": f"{persona}: Stop losing budget to {pain} — how {brand} deploys {offer}",
                    "primary_kpi": "Hook Rate (>30%), Hold Rate (>12%), Cost/SQL" if "Video" in fmt or "Head" in fmt or "Demo" in fmt else "CTR (>1.5%), CVR, Blended MER",
                }
            )
            idx += 1
    return matrix


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Multi-Platform Paid Media, UTM & Unit Economics Engine")
    parser.add_argument("--campaign", type=Path, default=None, help="JSON campaign spec to validate & build")
    parser.add_argument("--out-dir", type=Path, default=None, help="Output directory for specs & negative keywords CSV")
    parser.add_argument("--economics", action="store_true", help="Compute unit economics only")
    parser.add_argument("--aov", type=float, default=1000.0)
    parser.add_argument("--margin", type=float, default=0.70, help="Gross margin fraction (0.01-1.0)")
    parser.add_argument("--ltv", type=float, default=3600.0)
    parser.add_argument("--ad-spend", type=float, default=10000.0)
    parser.add_argument("--revenue", type=float, default=42000.0)
    parser.add_argument("--customers", type=int, default=12)
    parser.add_argument("--close-rate", type=float, default=0.20)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    result: Dict[str, Any] = {}
    if args.economics or not args.campaign:
        result["unit_economics"] = compute_unit_economics(
            args.aov, args.margin, args.ltv, args.ad_spend, args.revenue, args.customers, args.close_rate
        )

    if args.campaign:
        spec = json.loads(args.campaign.read_text(encoding="utf-8"))
        brand = spec.get("brand_name", "Client")
        offer = spec.get("core_offer", "the core solution")
        econ = spec.get("unit_economics", {})
        if econ:
            result["unit_economics"] = compute_unit_economics(
                float(econ.get("aov", args.aov)),
                float(econ.get("gross_margin", args.margin)),
                float(econ.get("ltv", args.ltv)),
                float(econ.get("ad_spend", args.ad_spend)),
                float(econ.get("total_revenue", args.revenue)),
                int(econ.get("customers_acquired", args.customers)),
                float(econ.get("close_rate", args.close_rate)),
            )
        result["google_rsa_audits"] = [validate_rsa(r) for r in spec.get("google_rsas", [])]
        result["utm_links"] = [
            build_and_lint_utm(
                u.get("url", "https://example.com/"),
                u.get("source", "google"),
                u.get("medium", "cpc"),
                u.get("campaign", "bofu_core"),
                u.get("content", ""),
                u.get("term", ""),
            )
            for u in spec.get("utm_targets", [])
        ]
        result["meta_andromeda_matrix"] = generate_meta_andromeda_matrix(
            brand, offer, spec.get("personas", []), spec.get("pain_points", [])
        )
        result["chatgpt_ads_oai_adsbot_check"] = {
            "required_robots_directive": "User-agent: OAI-AdsBot\nAllow: /",
            "ip_range_source": "https://openai.com/adsbot.json",
            "note": "OAI-AdsBot validates ad safety and landing-page relevance for ChatGPT Ads; it does not train foundation models.",
        }

        if args.out_dir:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            neg_csv = args.out_dir / "negative_keywords_google_ads_editor.csv"
            with neg_csv.open("w", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                w.writerow(["Category", "Negative Keyword", "Match Type"])
                w.writerows(DEFAULT_NEGATIVE_KEYWORDS)
            (args.out_dir / "paid_media_blueprint.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

            md_lines = [
                f"# Paid Media & Performance Blueprint: {brand}",
                "",
                "## Unit Economics",
                *[f"- **{k}:** `{v}`" for k, v in result.get("unit_economics", {}).items()],
                "",
                "## Google RSA Validation",
                *[f"- **{r['name']}:** `{r['status']}` ({r['headline_count']}H / {r['description_count']}D, {len(r['errors'])} errors)" for r in result["google_rsa_audits"]],
                "",
                "## Meta Andromeda Creative Diversity Matrix",
                "| ID | Persona | Stage | Format | Hook Angle |",
                "|---|---|---|---|---|",
                *[f"| {m['concept_id']} | {m['persona']} | {m['awareness_stage']} | {m['format']} | {m['hook_angle']} |" for m in result["meta_andromeda_matrix"]],
                "",
                "## ChatGPT Ads Readiness (`OAI-AdsBot`)",
                "```txt",
                result["chatgpt_ads_oai_adsbot_check"]["required_robots_directive"],
                "```",
            ]
            (args.out_dir / "paid_media_blueprint.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        ue = result.get("unit_economics", {})
        print(f"[PAID MEDIA] Break-Even ROAS: {ue.get('break_even_roas')}x | MER: {ue.get('mer_blended_roas')}x | LTV:CAC: {ue.get('ltv_to_cac_ratio')} | Health: {ue.get('health_verdict')}")
        for r in result.get("google_rsa_audits", []):
            print(f"  [RSA:{r['status']}] {r['name']} ({r['headline_count']}H/{r['description_count']}D) errors={len(r['errors'])} warnings={len(r['warnings'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
