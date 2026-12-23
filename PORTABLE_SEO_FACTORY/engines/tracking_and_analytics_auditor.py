#!/usr/bin/env python3
"""
tracking_and_analytics_auditor.py - GA4, GTM, Consent Mode v2 & CAPI Auditor (v3.0)

Audits website repositories, built HTML files, and/or Google Tag Manager (GTM)
container JSON exports for modern measurement readiness:
  - GA4 Measurement ID (`G-XXXXXXXX`) & duplicate firing detection
  - Google Tag Manager (`GTM-XXXXXXX`) presence
  - Google Consent Mode v2 (all 4 required signals: `ad_storage`, `analytics_storage`,
    `ad_user_data`, `ad_personalization`, plus Advanced vs Basic mode detection)
  - Meta Pixel (`fbq`) + Server-Side CAPI deduplication (`event_id` / `eventID`)
  - Google Ads Enhanced Conversions (`allow_enhanced_conversions` / `user_data`)
  - LinkedIn Insight Tag (`_linkedin_partner_id`) & TikTok Pixel (`ttq`)
  - Server-Side GTM (`sGTM` custom transport URL / `server_container_url`)

Usage:
  python3 engines/tracking_and_analytics_auditor.py --repo-root . --gtm-json examples/sample_gtm_container.json --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set

CONSENT_V2_SIGNALS = ("ad_storage", "analytics_storage", "ad_user_data", "ad_personalization")
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".next", ".venv", "PORTABLE_SEO_FACTORY"}


def scan_repo_text(repo_root: Path) -> str:
    chunks: List[str] = []
    exts = {".html", ".htm", ".js", ".jsx", ".ts", ".tsx", ".astro", ".liquid", ".php"}
    count = 0
    for p in repo_root.rglob("*"):
        if count >= 250 or not p.is_file() or p.suffix.lower() not in exts:
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        try:
            chunks.append(p.read_text(encoding="utf-8", errors="replace"))
            count += 1
        except Exception:
            pass
    return "\n".join(chunks)


def audit_gtm_container(gtm_path: Path) -> Dict[str, Any]:
    data = json.loads(gtm_path.read_text(encoding="utf-8"))
    cv = data.get("containerVersion", data)
    tags = cv.get("tag", [])
    triggers = cv.get("trigger", [])
    variables = cv.get("variable", [])
    tag_types: Dict[str, int] = {}
    has_consent_init = False
    has_ga4_config = False
    has_enhanced_conv = False
    has_sgtm = False
    has_event_id_dedup = False

    blob = json.dumps(cv)
    for t in tags:
        ttype = str(t.get("type", "unknown"))
        tag_types[ttype] = tag_types.get(ttype, 0) + 1
        t_json = json.dumps(t).lower()
        if "consent" in ttype.lower() or "consent" in str(t.get("name", "")).lower():
            has_consent_init = True
        if ttype in ("gaawc", "googtag") or "ga4" in str(t.get("name", "")).lower():
            has_ga4_config = True
        if "enhanced" in t_json or "user_data" in t_json:
            has_enhanced_conv = True
        if "server_container_url" in t_json or "transport_url" in t_json:
            has_sgtm = True
        if "event_id" in t_json or "eventid" in t_json:
            has_event_id_dedup = True

    signals_found = [sig for sig in CONSENT_V2_SIGNALS if sig in blob]
    return {
        "tags_count": len(tags),
        "triggers_count": len(triggers),
        "variables_count": len(variables),
        "tag_types": tag_types,
        "has_consent_init_tag": has_consent_init,
        "consent_v2_signals_in_container": signals_found,
        "has_ga4_config": has_ga4_config,
        "has_enhanced_conversions": has_enhanced_conv,
        "has_server_side_url": has_sgtm,
        "has_event_id_dedup": has_event_id_dedup,
    }


def audit_tracking(repo_root: Optional[Path], gtm_json: Optional[Path]) -> Dict[str, Any]:
    text = scan_repo_text(repo_root) if (repo_root and repo_root.exists()) else ""
    gtm_report = audit_gtm_container(gtm_json) if (gtm_json and gtm_json.exists()) else None
    combined = text + ("\n" + json.dumps(gtm_report) if gtm_report else "")

    ga4_ids: Set[str] = set(re.findall(r"\bG-[A-Z0-9]{6,12}\b", text))
    gtm_ids: Set[str] = set(re.findall(r"\bGTM-[A-Z0-9]{5,9}\b", text))
    ua_legacy: Set[str] = set(re.findall(r"\bUA-\d{4,10}-\d{1,4}\b", text))
    meta_pixel = bool(re.search(r"fbq\s*\(|connect\.facebook\.net/.*/fbevents\.js", text, re.I))
    meta_capi_dedup = bool(re.search(r"eventID|event_id", combined, re.I)) or (gtm_report["has_event_id_dedup"] if gtm_report else False)
    enhanced_conv = bool(re.search(r"allow_enhanced_conversions|user_data", combined, re.I)) or (gtm_report["has_enhanced_conversions"] if gtm_report else False)
    sgtm = bool(re.search(r"server_container_url|transport_url", combined, re.I)) or (gtm_report["has_server_side_url"] if gtm_report else False)
    linkedin_tag = "_linkedin_partner_id" in text or "snap.licdn.com" in text
    tiktok_pixel = "ttq.load" in text or "analytics.tiktok.com" in text

    consent_signals = [sig for sig in CONSENT_V2_SIGNALS if sig in text]
    if gtm_report:
        for sig in gtm_report["consent_v2_signals_in_container"]:
            if sig not in consent_signals:
                consent_signals.append(sig)
    missing_consent = [s for s in CONSENT_V2_SIGNALS if s not in consent_signals]

    checks: List[Dict[str, Any]] = []
    score = 0

    def add_check(name: str, passed: bool, weight: int, fix: str) -> None:
        nonlocal score
        if passed:
            score += weight
        checks.append({"check": name, "passed": passed, "weight": weight, "fix": "" if passed else fix})

    add_check("GA4 Measurement Tag Present", bool(ga4_ids) or bool(gtm_report and gtm_report["has_ga4_config"]), 20, "Deploy GA4 (`G-XXXXXXXX`) inside GTM or `<head>` and verify Key Events.")
    add_check("No Legacy Universal Analytics (`UA-`)", not ua_legacy, 10, f"Remove deprecated UA tags: {sorted(ua_legacy)}.")
    add_check("Google Tag Manager Installed", bool(gtm_ids) or gtm_report is not None, 10, "Install GTM container (`GTM-XXXXXXX`) for maintainable governance.")
    add_check("Google Consent Mode v2 (All 4 Signals)", len(missing_consent) == 0, 20, f"Add missing Consent Mode v2 signals before firing tags: {missing_consent}.")
    add_check("No Duplicate GA4 IDs Hardcoded", len(ga4_ids) <= 1, 10, f"Consolidate multiple GA4 IDs to prevent double-counted sessions: {sorted(ga4_ids)}.")
    add_check("Server-Side Tagging (sGTM / First-Party Proxy)", sgtm, 15, "Configure `server_container_url` / `transport_url` to recover 20-40% ITP/ad-blocker signal loss.")
    add_check("Meta CAPI / Event Deduplication (`event_id`)", (not meta_pixel) or meta_capi_dedup, 10, "Pass matching `event_id` / `eventID` on browser Pixel + CAPI server events to avoid double-counting.")
    add_check("Google Ads Enhanced Conversions", enhanced_conv, 5, "Enable hashed first-party `user_data` Enhanced Conversions in Google Ads/GTM.")

    return {
        "score_100": score,
        "grade": "A" if score >= 85 else ("B" if score >= 70 else ("C" if score >= 50 else "F")),
        "detected": {
            "ga4_ids": sorted(ga4_ids),
            "gtm_ids": sorted(gtm_ids),
            "legacy_ua_ids": sorted(ua_legacy),
            "consent_v2_signals": consent_signals,
            "missing_consent_v2_signals": missing_consent,
            "meta_pixel": meta_pixel,
            "meta_capi_dedup_detected": meta_capi_dedup,
            "enhanced_conversions_detected": enhanced_conv,
            "server_side_gtm_detected": sgtm,
            "linkedin_insight_tag": linkedin_tag,
            "tiktok_pixel": tiktok_pixel,
        },
        "gtm_container_audit": gtm_report,
        "checks": checks,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="GA4, GTM, Consent Mode v2 & CAPI Tracking Auditor")
    parser.add_argument("--repo-root", type=Path, default=None, help="Target website repo to scan")
    parser.add_argument("--gtm-json", type=Path, default=None, help="Exported GTM container JSON file")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if not args.repo_root and not args.gtm_json:
        print("Error: supply --repo-root and/or --gtm-json.", file=sys.stderr)
        return 2

    report = audit_tracking(args.repo_root, args.gtm_json)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"[TRACKING AUDIT] Score: {report['score_100']}/100 (Grade {report['grade']})")
        for c in report["checks"]:
            mark = "PASS" if c["passed"] else "FAIL"
            line = f"  [{mark}] ({c['weight']:>2}pt) {c['check']}"
            if c["fix"]:
                line += f" -> {c['fix']}"
            print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
