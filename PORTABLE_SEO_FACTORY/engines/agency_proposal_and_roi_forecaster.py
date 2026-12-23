#!/usr/bin/env python3
"""
agency_proposal_and_roi_forecaster.py - Forecast, Margin, Valuation & SOW Engine (v3.0)

Equips digital marketing & SEO agencies to price profitably, close faster, and
build exit-ready businesses:
  1. 12-Month Conservative / Base / Aggressive SEO + GEO + Paid Pipeline Forecast
  2. Agency Retainer Gross Margin & Pod Capacity Calculator (target 55-65%+ GM)
  3. 4-Pillar Agency Exit Valuation Audit (Earnings Quality, Owner Independence,
     Revenue Quality / Concentration, SOP & IP Ownership -> SDE/EBITDA multiples)
  4. Instant Client Proposal + 1-Page Statement of Work (Markdown)

Usage:
  python3 engines/agency_proposal_and_roi_forecaster.py --brand "Acme Cloud" --retainer 4500 --acv 18000 --json
  python3 engines/agency_proposal_and_roi_forecaster.py --valuation --annual-revenue 1200000 --net-income 300000 --founder-draw 120000 --replacement-salary 150000 --retainer-pct 75 --max-client-pct 15 --founder-hours 8 --sop-score 3 --ip-score 3 --json
"""

from __future__ import annotations

import argparse
import datetime
import json
from pathlib import Path
from typing import Any, Dict, Optional, Sequence


def forecast_12m_roi(
    monthly_organic_visits: int,
    cvr_pct: float,
    close_rate_pct: float,
    acv: float,
    monthly_retainer: float,
) -> Dict[str, Any]:
    annual_investment = monthly_retainer * 12.0
    scenarios: Dict[str, Any] = {}
    for label, traffic_mult, cvr_mult in [
        ("conservative", 1.35, 1.15),
        ("base", 2.10, 1.35),
        ("aggressive", 3.40, 1.55),
    ]:
        # Ramp curve average over 12 months is ~55% of exit-run-rate lift
        avg_visits = monthly_organic_visits * (1.0 + (traffic_mult - 1.0) * 0.55)
        eff_cvr = (cvr_pct / 100.0) * (1.0 + (cvr_mult - 1.0) * 0.65)
        leads_yr = avg_visits * eff_cvr * 12.0
        deals_yr = leads_yr * (close_rate_pct / 100.0)
        rev_yr = deals_yr * acv
        base_rev_yr = monthly_organic_visits * (cvr_pct / 100.0) * (close_rate_pct / 100.0) * acv * 12.0
        incremental_rev = max(0.0, rev_yr - base_rev_yr)
        roi_mult = round(incremental_rev / annual_investment, 2) if annual_investment > 0 else 0.0
        payback_months = round(annual_investment / max(incremental_rev / 12.0, 1.0), 1) if incremental_rev > 0 else None
        scenarios[label] = {
            "projected_exit_monthly_visits": int(round(monthly_organic_visits * traffic_mult)),
            "incremental_leads_12m": int(round(max(0.0, leads_yr - monthly_organic_visits * (cvr_pct / 100.0) * 12.0))),
            "incremental_deals_12m": round(max(0.0, deals_yr - monthly_organic_visits * (cvr_pct / 100.0) * (close_rate_pct / 100.0) * 12.0), 1),
            "incremental_revenue_12m": round(incremental_rev, 2),
            "roi_multiple_on_retainer": roi_mult,
            "est_payback_months": payback_months,
        }
    return {
        "assumptions": {
            "baseline_monthly_visits": monthly_organic_visits,
            "cvr_pct": cvr_pct,
            "close_rate_pct": close_rate_pct,
            "acv": acv,
            "monthly_retainer": monthly_retainer,
            "annual_investment": round(annual_investment, 2),
        },
        "disclaimer": "Directional forecast model based on supplied baselines and ramp assumptions, not a guarantee of search rankings.",
        "scenarios": scenarios,
    }


def calculate_agency_margin(
    monthly_retainer: float,
    monthly_hours: float,
    blended_hourly_cost: float,
    tool_cost_per_client: float = 120.0,
) -> Dict[str, Any]:
    labor_cost = monthly_hours * blended_hourly_cost
    cogs = labor_cost + tool_cost_per_client
    gross_profit = monthly_retainer - cogs
    gm_pct = (gross_profit / monthly_retainer * 100.0) if monthly_retainer > 0 else 0.0
    effective_hourly = monthly_retainer / monthly_hours if monthly_hours > 0 else 0.0
    status = "ELITE" if gm_pct >= 65 else ("HEALTHY" if gm_pct >= 55 else ("THIN" if gm_pct >= 40 else "UNDERPRICED"))
    return {
        "monthly_retainer": round(monthly_retainer, 2),
        "cogs_total": round(cogs, 2),
        "gross_profit": round(gross_profit, 2),
        "gross_margin_pct": round(gm_pct, 1),
        "effective_hourly_rate": round(effective_hourly, 2),
        "status": status,
        "recommended_min_retainer_60pct_gm": round(cogs / 0.40, 2),
    }


def calculate_exit_valuation(
    annual_revenue: float,
    reported_net_income: float,
    founder_draw_total: float,
    market_replacement_salary: float,
    recurring_retainer_pct: float,
    max_client_concentration_pct: float,
    founder_delivery_hours_per_week: float,
    sop_score: int,
    ip_score: int,
    currency: str = "USD",
) -> Dict[str, Any]:
    sde = reported_net_income + founder_draw_total
    norm_ebitda = max(0.0, sde - market_replacement_salary)

    p1 = 0 if (norm_ebitda <= 0 or reported_net_income < 0) else (1 if sde / max(annual_revenue, 1) < 0.15 else (2 if sde / max(annual_revenue, 1) < 0.28 else 3))
    p2 = 0 if founder_delivery_hours_per_week > 25 else (1 if founder_delivery_hours_per_week > 12 else (2 if founder_delivery_hours_per_week > 4 else 3))
    p3 = 0 if (recurring_retainer_pct < 25 or max_client_concentration_pct > 35) else (1 if (recurring_retainer_pct < 50 or max_client_concentration_pct > 22) else (2 if (recurring_retainer_pct < 75 or max_client_concentration_pct > 15) else 3))
    p4 = max(0, min(3, round((sop_score + ip_score) / 2.0)))

    total_pts = p1 + p2 + p3 + p4  # 0 to 12
    # Conservative agency M&A heuristic
    sde_mult = round(1.5 + (total_pts / 12.0) * 2.0, 2)
    ebitda_mult = round(2.5 + (total_pts / 12.0) * 3.0, 2)
    return {
        "currency": currency,
        "sde": round(sde, 2),
        "normalized_ebitda": round(norm_ebitda, 2),
        "score_out_of_12": total_pts,
        "pillars": {
            "earnings_quality": p1,
            "owner_independence": p2,
            "revenue_quality": p3,
            "sops_and_ip_ownership": p4,
        },
        "estimated_sde_multiple": sde_mult,
        "estimated_ebitda_multiple": ebitda_mult,
        "indicative_val_sde": round(sde * sde_mult, 2),
        "indicative_val_ebitda": round(norm_ebitda * ebitda_mult, 2),
        "note": "Directional planning heuristic, not a formal M&A appraisal.",
    }


def render_sow_md(brand: str, agency: str, retainer: float, forecast: Dict[str, Any], margin: Dict[str, Any]) -> str:
    today = datetime.date.today().isoformat()
    base = forecast["scenarios"]["base"]
    return f"""# 1-Page Executive Proposal & Statement of Work (SOW)

- **Client:** {brand}
- **Prepared By:** {agency}
- **Date:** {today}
- **Monthly Investment:** `${retainer:,.2f}/month` (or 14-day Pilot Sprint first)

## 1. Scope & Deliverables
1. **Days 1–14 (Foundation & Quick Wins):** Full 12-dimension SEO/GEO baseline, Tracking/Consent Mode v2 audit, JSON-LD `@graph` cleanup, `robots.txt` + `Content-Signal` + `llms.txt` v2.1, initial Compact BOFU pages.
2. **Days 15–45 (Demand Capture & CRO):** Comparison (`/vs-`) & `/support/` fan-out hubs, internal link mesh optimization, interactive ROI/calculator embed, landing-page CRO & paid media message-match.
3. **Days 46–90 (Compounding & Reporting):** GSC striking-distance & decay refreshes, multi-channel repurposing pack, digital PR/listicle outreach, and 90-day QBR executive delta scorecard.

## 2. Modeled 12-Month Business Case (Directional)
- **Conservative:** +{forecast['scenarios']['conservative']['incremental_deals_12m']} deals (`${forecast['scenarios']['conservative']['incremental_revenue_12m']:,.0f}` incremental)
- **Base Case:** +{base['incremental_deals_12m']} deals (`${base['incremental_revenue_12m']:,.0f}` incremental | `{base['roi_multiple_on_retainer']}x` on retainer)
- **Aggressive:** +{forecast['scenarios']['aggressive']['incremental_deals_12m']} deals (`${forecast['scenarios']['aggressive']['incremental_revenue_12m']:,.0f}` incremental)

## 3. Acceptance & Governance
- Automated CI checks pass (`verify_schema_integrity.py`, `geo_anti_slop_sanitizer.py --strict`, `compliance_gatekeeper.py`).
- Client retains 100% ownership of published website code, accounts, and data exports upon payment.
- Internal Agency Check (omit from client copy): Estimated Gross Margin = `{margin['gross_margin_pct']}%` (`{margin['status']}`).
"""


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Agency ROI Forecast, Retainer Margin, Valuation & SOW Generator")
    parser.add_argument("--brand", default="Client Entity")
    parser.add_argument("--agency", default="Growth Agency Partner")
    parser.add_argument("--visits", type=int, default=4000)
    parser.add_argument("--cvr", type=float, default=2.2)
    parser.add_argument("--close-rate", type=float, default=20.0)
    parser.add_argument("--acv", type=float, default=18000.0)
    parser.add_argument("--retainer", type=float, default=4500.0)
    parser.add_argument("--hours", type=float, default=24.0)
    parser.add_argument("--hourly-cost", type=float, default=65.0)
    parser.add_argument("--valuation", action="store_true")
    parser.add_argument("--annual-revenue", type=float, default=1_200_000.0)
    parser.add_argument("--net-income", type=float, default=280_000.0)
    parser.add_argument("--founder-draw", type=float, default=120_000.0)
    parser.add_argument("--replacement-salary", type=float, default=140_000.0)
    parser.add_argument("--retainer-pct", type=float, default=75.0)
    parser.add_argument("--max-client-pct", type=float, default=15.0)
    parser.add_argument("--founder-hours", type=float, default=10.0)
    parser.add_argument("--sop-score", type=int, default=3)
    parser.add_argument("--ip-score", type=int, default=3)
    parser.add_argument("--out-sow", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    out: Dict[str, Any] = {
        "roi_forecast_12m": forecast_12m_roi(args.visits, args.cvr, args.close_rate, args.acv, args.retainer),
        "agency_margin": calculate_agency_margin(args.retainer, args.hours, args.hourly_cost),
    }
    if args.valuation:
        out["exit_valuation"] = calculate_exit_valuation(
            args.annual_revenue,
            args.net_income,
            args.founder_draw,
            args.replacement_salary,
            args.retainer_pct,
            args.max_client_pct,
            args.founder_hours,
            args.sop_score,
            args.ip_score,
        )
    if args.out_sow:
        args.out_sow.parent.mkdir(parents=True, exist_ok=True)
        args.out_sow.write_text(render_sow_md(args.brand, args.agency, args.retainer, out["roi_forecast_12m"], out["agency_margin"]), encoding="utf-8")

    if args.json:
        print(json.dumps(out, indent=2))
    else:
        base = out["roi_forecast_12m"]["scenarios"]["base"]
        m = out["agency_margin"]
        print(f"[FORECAST] Base 12m Incremental: ${base['incremental_revenue_12m']:,.0f} ({base['roi_multiple_on_retainer']}x) | Margin: {m['gross_margin_pct']}% ({m['status']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
