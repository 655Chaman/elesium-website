#!/usr/bin/env python3
"""
lead_gen_diagnostics.py - Backward Lead-Gen Funnel, Dual-Line Rank Trust & Link-Impact Engine (v3.2)

Implements the complete operational monitoring loop for Digital Lead Assets & local SEO sites:
  1. Backward Lead-Gen Diagnostic (`Traffic -> Measure Conversion -> Improve Conversion -> Scale`):
       - Statistical reliability check (warns when sessions < 100 — small-sample noise!)
       - Computes true Conversion Rate (`(calls + forms + texts) / sessions`), Close Rate, Revenue,
         Paid-Ads Equivalent Spend Saved, and "Double-Your-CVR" Revenue Leverage (2x leads at 0 extra traffic).
       - Pinpoints the EXACT single broken link: NO_TRAFFIC, TRACKING_BLIND, LOW_CONVERSION,
         LOW_CLOSE_RATE, or READY_TO_SCALE + prioritized CRO fix checklist.
  2. Dual-Line Rank Stabilization Check:
       - Compares independent tracker rank (clean naked-IP) vs filtered GSC average position.
       - Flags `CONFIRMED_TRUSTED` when both agree within <= 3 spots, `DANCE_UNSTABILIZED` when
         recent swings >= 10 spots (warning: WAIT — do not build links during volatility!).
  3. Link-Impact Delta Tracker & Client-Safe Report Redactor:
       - Measures average rank delta per indexed link event.
       - Exports `client_safe_link_report.md` summarizing link indexation date + movement
         while STRIPPING all raw private backlink URLs.

Usage:
  python3 engines/lead_gen_diagnostics.py --input examples/sample_lead_diagnostics.json --out-dir dist/diag --json
"""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


def diagnose_funnel(data: Dict[str, Any]) -> Dict[str, Any]:
    sessions = max(0, int(data.get("sessions", 0)))
    tracking_active = bool(data.get("tracking_active", True))
    calls = max(0, int(data.get("calls", 0)))
    forms = max(0, int(data.get("forms", 0)))
    texts = max(0, int(data.get("texts", 0)))
    strategy = str(data.get("strategy", "DTB")).upper()
    total_leads = calls + (0 if strategy == "PPL" else (forms + texts))
    qualified_leads = max(0, int(data.get("qualified_leads", total_leads)))
    closed_jobs = max(0, int(data.get("closed_jobs", 0)))
    avg_job_value = float(data.get("avg_job_value_usd", 0.0))
    avg_cpc = float(data.get("avg_cpc_usd", 0.0))
    ppl_payout = float(data.get("ppl_payout_per_call_usd", 0.0))
    has_sticky_cta = bool(data.get("has_sticky_cta", False))
    has_real_team_photo = bool(data.get("has_real_team_photo", False))
    has_linked_license = bool(data.get("has_linked_license", False))
    has_text_widget = bool(data.get("has_text_widget", False))

    cvr = (total_leads / sessions) if sessions > 0 else 0.0
    close_rate = (closed_jobs / qualified_leads) if qualified_leads > 0 else 0.0
    reliable_sample = sessions >= 100

    # Revenue & Paid-Ads savings math
    est_revenue_dtb = round(closed_jobs * avg_job_value, 2)
    est_revenue_ppl = round(qualified_leads * ppl_payout, 2)
    paid_equiv_clicks_cost = round(sessions * avg_cpc, 2) if avg_cpc > 0 else 0.0
    est_paid_cac = round((avg_cpc / max(0.01, cvr)) / max(0.01, close_rate), 2) if (avg_cpc > 0 and cvr > 0 and close_rate > 0) else 0.0

    # Broken link pinpointing (strict backward order: Traffic -> Measure -> Convert -> Close -> Scale)
    fix_queue: List[Dict[str, str]] = []
    if not tracking_active:
        bottleneck = "TRACKING_BLIND"
        fix_queue.append({"priority": "P0", "action": "Install dedicated call-tracking number (+ form/text capture for DTB) BEFORE spending on SEO/ads. Enable email/SMS form notifications so leads are never silently dropped."})
    elif sessions < 30:
        bottleneck = "NO_TRAFFIC"
        fix_queue.append({"priority": "P0", "action": "Volume is too low (<30 sessions). Expand geo-intent clusters, verify indexing in GSC, or open a low-spend Paid Ads valve to validate conversion rate."})
    elif not reliable_sample:
        bottleneck = "LOW_SAMPLE_WAIT"
        fix_queue.append({"priority": "P1", "action": f"Only {sessions} sessions recorded (<100 reliability floor). Do NOT trust CVR% yet — drive traffic past 100+ sessions before declaring CRO winners."})
    elif cvr < 0.05:
        bottleneck = "LOW_CONVERSION"
    elif qualified_leads >= 10 and closed_jobs > 0 and close_rate < 0.15:
        bottleneck = "LOW_CLOSE_RATE"
        fix_queue.append({"priority": "P1", "action": "Site converts visitors well, but close rate is <15%. Audit renter answer speed, missed-call voicemail drop, or lead qualification filters."})
    else:
        bottleneck = "READY_TO_SCALE"
        fix_queue.append({"priority": "SCALE", "action": "Traffic, tracking, and conversion rate are healthy. Scale winning clusters, adjacent cities, and duplicate the asset blueprint."})

    # High-impact local CRO multiplier checklist
    if not has_sticky_cta:
        fix_queue.append({"priority": "P1", "action": "Add a sticky top/bottom tap-to-call bar — field tests show sticky phone bars can lift call volume dramatically with zero extra traffic."})
    if not has_real_team_photo:
        fix_queue.append({"priority": "P1", "action": "Replace stock photos with authentic crew, truck, or completed-job imagery to eliminate hesitation and build immediate buyer certainty."})
    if not has_linked_license:
        fix_queue.append({"priority": "P2", "action": "Display the public license number linked directly to the official state registry verification page."})
    if strategy == "DTB" and not has_text_widget:
        fix_queue.append({"priority": "P2", "action": "Enable an SMS / text-to-lead option for mobile visitors who prefer texting over calling."})

    return {
        "strategy": strategy,
        "sessions": sessions,
        "total_leads": total_leads,
        "breakdown": {"calls": calls, "forms": 0 if strategy == "PPL" else forms, "texts": 0 if strategy == "PPL" else texts},
        "qualified_leads": qualified_leads,
        "closed_jobs": closed_jobs,
        "cvr_pct": round(cvr * 100.0, 2),
        "close_rate_pct": round(close_rate * 100.0, 2),
        "reliable_sample_100plus": reliable_sample,
        "bottleneck": bottleneck,
        "double_cvr_leverage": {
            "current_leads": total_leads,
            "doubled_cvr_leads_at_same_traffic": total_leads * 2,
            "doubled_cvr_revenue_usd": round((est_revenue_ppl if strategy == "PPL" else est_revenue_dtb) * 2, 2),
        },
        "economics": {
            "est_revenue_usd": est_revenue_ppl if strategy == "PPL" else est_revenue_dtb,
            "paid_equiv_traffic_value_usd": paid_equiv_clicks_cost,
            "est_paid_cac_at_current_cvr_usd": est_paid_cac,
        },
        "fix_queue": fix_queue,
    }


def analyze_dual_rank(history: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not history:
        return {"status": "NO_DATA", "points": 0, "recommendation": "Add daily/weekly tracker_rank and gsc_avg_pos points to verify rank stability."}

    latest = history[-1]
    t_ranks = [float(p["tracker_rank"]) for p in history if p.get("tracker_rank") is not None]
    g_ranks = [float(p["gsc_avg_pos"]) for p in history if p.get("gsc_avg_pos") is not None]
    abs_ranks = [float(p["absolute_visual_rank"]) for p in history if p.get("absolute_visual_rank") is not None]

    latest_gap = None
    if latest.get("tracker_rank") is not None and latest.get("gsc_avg_pos") is not None:
        latest_gap = round(abs(float(latest["tracker_rank"]) - float(latest["gsc_avg_pos"])), 2)

    swing = round(max(t_ranks) - min(t_ranks), 2) if len(t_ranks) >= 2 else 0.0
    if swing >= 10:
        status = "DANCE_UNSTABILIZED"
        rec = "WAIT before building backlinks — large data-center swings (>=10 spots) signal active Google dance / debut volatility."
    elif latest_gap is not None and latest_gap <= 3.0:
        status = "CONFIRMED_TRUSTED"
        rec = "Independent tracker and filtered GSC agree within <=3 spots — rankings are reliable. Proceed with 1-link-at-a-time drip testing if below #1."
    elif latest_gap is not None:
        status = "TRACKER_GSC_DIVERGENCE"
        rec = f"Tracker vs GSC gap is {latest_gap} positions — verify city geo-pinning and exclude branded queries in GSC."
    else:
        status = "SINGLE_SOURCE_ONLY"
        rec = "Log both naked-IP tracker rank and filtered GSC position to confirm real movement."

    return {
        "status": status,
        "points": len(history),
        "latest_tracker_rank": t_ranks[-1] if t_ranks else None,
        "latest_gsc_pos": g_ranks[-1] if g_ranks else None,
        "latest_absolute_visual_rank": abs_ranks[-1] if abs_ranks else None,
        "latest_gap": latest_gap,
        "recent_swing_positions": swing,
        "recommendation": rec,
    }


def analyze_link_impacts(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not events:
        return {"events": 0, "avg_rank_delta": 0.0, "positive_moves": 0, "client_safe_rows": []}

    deltas: List[float] = []
    pos_moves = 0
    safe_rows: List[Dict[str, Any]] = []
    for idx, ev in enumerate(events, start=1):
        before = float(ev.get("rank_before", 0))
        after = float(ev.get("rank_after", 0))
        # Positive delta = moved closer to #1 (e.g. 14 -> 6 = +8 spots improved)
        delta = round(before - after, 2)
        deltas.append(delta)
        if delta > 0:
            pos_moves += 1
        # NEVER expose raw private `source_url` in client-safe output
        safe_rows.append(
            {
                "event_id": ev.get("event_id") or f"Link #{idx}",
                "anchor_bucket": ev.get("anchor_bucket", "lsi_partial"),
                "indexed_date": ev.get("indexed_date", "pending"),
                "rank_before": before,
                "rank_after": after,
                "spots_improved": delta,
                "outcome": "POSITIVE_LIFT" if delta > 0 else ("HOLD" if delta == 0 else "DROP_INVESTIGATE"),
            }
        )

    return {
        "events": len(events),
        "positive_moves": pos_moves,
        "hit_rate_pct": round(100.0 * pos_moves / len(events), 1),
        "avg_rank_delta": round(statistics.mean(deltas), 2),
        "total_spots_improved": round(sum(deltas), 2),
        "client_safe_rows": safe_rows,
    }


def render_client_safe_link_md(brand: str, link_res: Dict[str, Any]) -> str:
    lines = [
        f"# Authority & Link-Impact Summary — {brand}",
        "",
        "> Raw private placement URLs are intentionally withheld from client reports; every entry tracks verified indexation date, anchor bucket, and measured ranking impact.",
        "",
        f"- **Tracked Events:** `{link_res['events']}` | **Hit Rate:** `{link_res.get('hit_rate_pct', 0)}%` | **Avg Delta:** `{link_res['avg_rank_delta']:+.2f}` spots | **Net Lift:** `{link_res.get('total_spots_improved', 0):+.2f}` spots",
        "",
        "| Event | Anchor Bucket | Indexed Date | Before | After | Spots Moved | Outcome |",
        "|---|---|---|---:|---:|---:|---|",
    ]
    for r in link_res["client_safe_rows"]:
        lines.append(
            f"| {r['event_id']} | `{r['anchor_bucket']}` | {r['indexed_date']} | #{r['rank_before']:.0f} | #{r['rank_after']:.0f} | **{r['spots_improved']:+.1f}** | `{r['outcome']}` |"
        )
    return "\n".join(lines) + "\n"


def render_diag_md(report: Dict[str, Any]) -> str:
    fn = report["funnel"]
    dr = report["dual_rank"]
    li = report["link_impacts"]
    lines = [
        f"# Backward Lead-Gen & Rank Stabilization Report — {report['asset']}",
        "",
        f"- **Primary Bottleneck:** `{fn['bottleneck']}` (`{fn['strategy']}`)",
        f"- **Funnel:** `{fn['sessions']}` sessions -> `{fn['total_leads']}` leads (**`{fn['cvr_pct']}%` CVR**) -> `{fn['closed_jobs']}` jobs (`{fn['close_rate_pct']}%` close rate)",
        f"- **Double-Your-CVR Upside (0 Extra Traffic):** `{fn['double_cvr_leverage']['current_leads']}` -> **`{fn['double_cvr_leverage']['doubled_cvr_leads_at_same_traffic']}` leads/mo** (`${fn['double_cvr_leverage']['doubled_cvr_revenue_usd']:,.2f}` est. revenue)",
        f"- **Paid-Ads Equivalent Traffic Value:** `${fn['economics']['paid_equiv_traffic_value_usd']:,.2f}` | **Est. Paid CAC:** `${fn['economics']['est_paid_cac_at_current_cvr_usd']:,.2f}`",
        f"- **Dual-Line Rank Status:** `{dr['status']}` — {dr['recommendation']}",
        f"- **Link-Impact Avg Delta:** `{li['avg_rank_delta']:+.2f}` spots across `{li['events']}` indexed events",
        "",
        "## Prioritized Fix Queue",
        *[f"- **[{x['priority']}]** {x['action']}" for x in fn["fix_queue"]],
    ]
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Backward Lead-Gen Funnel, Dual-Line Rank Trust & Client-Safe Link-Impact Engine")
    parser.add_argument("--input", type=Path, required=True, help="JSON fixture with funnel, rank_history, and link_events")
    parser.add_argument("--out-dir", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    report = {
        "asset": payload.get("asset", "Digital Lead Asset"),
        "funnel": diagnose_funnel(payload),
        "dual_rank": analyze_dual_rank(payload.get("rank_history", [])),
        "link_impacts": analyze_link_impacts(payload.get("link_events", [])),
    }

    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "lead_diagnostics.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        (args.out_dir / "lead_diagnostics.md").write_text(render_diag_md(report), encoding="utf-8")
        (args.out_dir / "client_safe_link_report.md").write_text(render_client_safe_link_md(report["asset"], report["link_impacts"]), encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        fn = report["funnel"]
        print(f"[LEAD DIAG] Bottleneck={fn['bottleneck']} | CVR={fn['cvr_pct']}% | Rank={report['dual_rank']['status']} | LinkAvg={report['link_impacts']['avg_rank_delta']:+.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
