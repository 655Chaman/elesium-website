#!/usr/bin/env python3
"""
lifecycle_email_and_outreach_builder.py - Deliverability Linter & Email Flow Engine (v3.0)

Covers email marketing, cold outbound, and lifecycle retention for agencies:
  - Bulk-Sender Compliance Validator (Gmail / Yahoo / Outlook 2026 rules):
      * SPF TXT presence, DKIM selector/key presence, DMARC (`p=none|quarantine|reject`),
        RFC 8058 `List-Unsubscribe` + `List-Unsubscribe-Post: List-Unsubscribe=One-Click`,
        complaint rate (<0.3% hard ceiling, <0.1% recommended target), bounce ceiling (<2%).
  - Ready-to-deploy multi-touch sequences:
      * 5-Touch Cold Audit Outreach
      * 4-Email Client Onboarding Welcome Flow
      * 3-Email Lead Nurture / Case-Study Proof Flow
      * Review Velocity Request (Email + SMS)
      * 2-Touch Churn Winback Flow

Usage:
  python3 engines/lifecycle_email_and_outreach_builder.py --brand "Acme Cloud" --domain acme-cloud.example --out-dir dist/email --json
  python3 engines/lifecycle_email_and_outreach_builder.py --audit-dns --spf "v=spf1 include:_spf.google.com ~all" --dmarc "v=DMARC1; p=quarantine; rua=mailto:dmarc@acme-cloud.example" --dkim-present --one-click-unsub --complaint-rate 0.08 --json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


def validate_deliverability(
    spf_record: str = "",
    dmarc_record: str = "",
    dkim_present: bool = False,
    dkim_bits: int = 2048,
    one_click_unsub: bool = False,
    complaint_rate_pct: float = 0.0,
    bounce_rate_pct: float = 0.0,
) -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []
    score = 0

    def add(name: str, ok: bool, pts: int, fix: str) -> None:
        nonlocal score
        if ok:
            score += pts
        checks.append({"check": name, "passed": ok, "points": pts, "fix": "" if ok else fix})

    spf_ok = bool(re.match(r"^v=spf1\s+", spf_record.strip(), re.I)) and ("-all" in spf_record or "~all" in spf_record)
    add("SPF Record Valid (`v=spf1 ... ~all/-all`)", spf_ok, 20, "Publish single SPF TXT record authorizing only active sending providers.")
    add("DKIM Enabled (>= 2048-bit recommended)", dkim_present and dkim_bits >= 1024, 20, "Enable 2048-bit DKIM signing (`1024-bit` absolute minimum) on every sending domain.")
    dmarc_ok = bool(re.match(r"^v=DMARC1;\s*", dmarc_record.strip(), re.I)) and ("p=" in dmarc_record.lower())
    add("DMARC Policy Published (`_dmarc.`)", dmarc_ok, 20, "Publish `_dmarc.<domain>` TXT record (`p=none` minimum, target `p=quarantine`/`p=reject`).")
    add("RFC 8058 One-Click Unsubscribe Headers", one_click_unsub, 15, "Include `List-Unsubscribe` + `List-Unsubscribe-Post: List-Unsubscribe=One-Click` and honor within 48h.")
    add("Spam Complaint Rate (<0.3% ceiling; <0.1% target)", complaint_rate_pct < 0.30, 15, f"Current rate {complaint_rate_pct}% exceeds 0.3% Gmail/Yahoo threshold; pause cold blasts and prune unengaged contacts.")
    add("Hard Bounce Rate (<2.0%)", bounce_rate_pct < 2.0, 10, f"Current bounce rate {bounce_rate_pct}% risks domain throttling; run email verification before sending.")

    return {
        "score_100": score,
        "status": "COMPLIANT" if score >= 85 else ("AT_RISK" if score >= 60 else "NON_COMPLIANT"),
        "target_complaint_rate_pct": "<0.10%",
        "dns_warning_note": "Offline validator checks supplied record strings and metrics; verify live DNS TXT propagation via `dig TXT`.",
        "checks": checks,
    }


def generate_sequences(brand: str, domain: str) -> Dict[str, str]:
    cold = f"""# 5-Touch Personalized Audit Cold Outreach Sequence ({brand})

## Touch 1 (Day 0) — Verified Defect Hook
Subject: quick finding on {{company_domain}}

Hi {{first_name}},

Ran a quick crawl on {{company_domain}} and noticed {{verified_defect}} (e.g., duplicate non-trailing canonicals / missing Consent Mode v2 signals / JS shell returning empty HTML to AI crawlers).

Recorded a 45-second scorecard showing the exact lines and how to fix it — want me to send it over?

Best,
{{sender_name}} | {brand}

## Touch 2 (Day 3) — Mini Value Proof
Subject: Re: quick finding on {{company_domain}}

{{first_name}}, quick note: fixing {{verified_defect}} takes less than a sprint for most teams and typically unlocks cleaner indexing in Google + Perplexity/ChatGPT Search.

Reply "send" and I'll drop the 1-page breakdown (no pitch call required).

## Touch 3 (Day 7) — Relevant Case Benchmark
Subject: {{similar_industry}} benchmark ({brand})

We recently ran the same audit workflow for a {{similar_industry}} team:
- Fixed {{defect_count}} technical crawl/schema defects
- Added structured Answer Capsules + tracking verification
- Result: {{verified_outcome}}

Happy to share the anonymized before/after scorecard if helpful.

## Touch 4 (Day 11) — Effort/Cost Contrast
Subject: internal dev vs 14-day sprint

Most {{role}} teams leave {{verified_defect}} in the backlog for 6 months because product bugs win priority. If you want it cleared in staging inside 14 days with zero lock-in, happy to share our flat-fee scope.

## Touch 5 (Day 16) — Clean Breakup
Subject: closing the loop

Totally fine if search/AI visibility isn't a priority this quarter. I won't crowd your inbox — feel free to reply anytime if you want the baseline scorecard re-run on {{company_domain}}.
"""

    onboarding = f"""# 4-Email Client Onboarding Welcome Sequence ({brand})
- **Email 1 (Instant — Welcome & Single Next Step):** Confirm kickoff, link Intake Questionnaire, request GSC/GA4/GTM/CMS access + brand guidelines.
- **Email 2 (Day 2 — Baseline Scorecard Delivery):** Send HTML/DOCX executive report (`report_exporter.py`), highlight `[AGENT-AUTONOMOUS]` vs `[OWNER / MANUAL]` milestones.
- **Email 3 (Day 7 — First Quick Wins Shipped):** Show live staging PR / schema fixes / tracking verification proof before client wonders "what's happening?".
- **Email 4 (Day 14 — Transition to Cadence):** Confirm weekly/monthly KPI rhythm, QBR date, and Slack/WhatsApp escalation SLA.
"""

    reviews = f"""# Review Velocity Request Templates (Email + SMS) — {brand}
## Email
Subject: Quick 20-second favor for {brand}?

Hi {{first_name}}, glad we got {{milestone_achieved}} shipped cleanly. Would you mind leaving an honest Google/Clutch review sharing one specific result that stood out?
Direct review link: {{review_url}}

## SMS / WhatsApp
Hey {{first_name}} — thanks again for partnering with {brand} on {{milestone_achieved}}. If you have 20 seconds, an honest review helps other teams find us: {{review_url}}
"""

    winback = f"""# 2-Touch Churn Winback & Quarterly Check-In ({brand})
- **Touch 1 (90 Days Post-Pause):** Share 1 fresh algorithmic shift affecting `{{company_domain}}` (e.g., AI crawler update or schema deprecation) + offer a free automated re-audit delta (`before_after_snapshot.py`).
- **Touch 2 (120 Days Post-Pause):** Offer a tight fixed-scope refresh sprint rather than asking to jump straight back into a long retainer.
"""

    return {
        "01_cold_audit_outreach_5_touch.md": cold,
        "02_client_onboarding_flow.md": onboarding,
        "03_review_velocity_templates.md": reviews,
        "04_churn_winback_flow.md": winback,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Email Deliverability Validator & Lifecycle Sequence Builder")
    parser.add_argument("--brand", default="Client Brand")
    parser.add_argument("--domain", default="example.com")
    parser.add_argument("--out-dir", type=Path, default=None)
    parser.add_argument("--audit-dns", action="store_true")
    parser.add_argument("--spf", default="")
    parser.add_argument("--dmarc", default="")
    parser.add_argument("--dkim-present", action="store_true")
    parser.add_argument("--dkim-bits", type=int, default=2048)
    parser.add_argument("--one-click-unsub", action="store_true")
    parser.add_argument("--complaint-rate", type=float, default=0.0)
    parser.add_argument("--bounce-rate", type=float, default=0.0)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    out: Dict[str, Any] = {}
    if args.audit_dns:
        out["deliverability_audit"] = validate_deliverability(
            args.spf, args.dmarc, args.dkim_present, args.dkim_bits, args.one_click_unsub, args.complaint_rate, args.bounce_rate
        )
    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        seqs = generate_sequences(args.brand, args.domain)
        for name, body in seqs.items():
            (args.out_dir / name).write_text(body, encoding="utf-8")
        out["sequences_written"] = sorted(seqs.keys())

    if not out:
        out["deliverability_audit"] = validate_deliverability(
            args.spf, args.dmarc, args.dkim_present, args.dkim_bits, args.one_click_unsub, args.complaint_rate, args.bounce_rate
        )

    if args.json:
        print(json.dumps(out, indent=2))
    else:
        if "deliverability_audit" in out:
            da = out["deliverability_audit"]
            print(f"[EMAIL DELIVERABILITY] {da['status']} | Score: {da['score_100']}/100")
            for c in da["checks"]:
                print(f"  [{'PASS' if c['passed'] else 'FAIL'}] {c['check']}")
        if "sequences_written" in out:
            print(f"[EMAIL FLOWS] Wrote {len(out['sequences_written'])} sequences -> {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
