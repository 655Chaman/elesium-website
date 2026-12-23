#!/usr/bin/env python3
"""
factory.py - Unified Master CLI for Portable SEO, GEO & Digital Marketing Agency OS (v3.2)

One single memorable command surface routing every capability inside PORTABLE_SEO_FACTORY:
  python3 factory.py doctor                # Check Python version & optional packages
  python3 factory.py audit [args...]       # 12-dim SEO+GEO repo scorecard
  python3 factory.py grade [args...]       # 9-pillar brutal grader
  python3 factory.py crawl [args...]       # Live URL polite SEO/GEO/security crawler
  python3 factory.py dash [args...]        # Interactive HTML Command Center dashboard
  python3 factory.py client [args...]      # Multi-client agency workspace manager
  python3 factory.py schema [args...]      # Schema.org v30.1 builder & deprecation linter
  python3 factory.py discovery [args...]   # Robots.txt + Content-Signal + llms.txt v2.1 + A2A
  python3 factory.py hreflang [args...]    # International SEO & hreflang validator/builder
  python3 factory.py migrate [args...]     # Zero-drop 301 map + chain/loop detector
  python3 factory.py decay [args...]       # Content decay & keyword cannibalization detector
  python3 factory.py rag-probe [args...]   # Semantic RAG chunk auditor & BM25 citation probe
  python3 factory.py paid [args...]        # Google/Meta/LinkedIn/ChatGPT Ads + MER/ROAS/UTM
  python3 factory.py tracking [args...]    # GA4/GTM/Consent Mode v2/sGTM/CAPI auditor
  python3 factory.py cro [args...]         # 12-point CRO auditor + A/B z-test + SRM
  python3 factory.py briefs [args...]      # 90-day editorial calendar & writer briefs
  python3 factory.py repurpose [args...]   # 7-channel campaign atomization pack
  python3 factory.py email [args...]       # SPF/DKIM/DMARC/RFC 8058 + 5 sequences
  python3 factory.py proposal [args...]    # ROI forecast, retainer margin, exit valuation, SOW
  python3 factory.py diff [args...]        # Before vs After client delta report
  python3 factory.py ci [args...]          # Drop-in GitHub Actions / GitLab / _headers gates
  python3 factory.py keywords [args...]    # $0 keyword & GSC strike-zone miner
  python3 factory.py generate [args...]    # Programmatic BOFU HTML/sitemap/llms generator
  python3 factory.py slop [args...]        # Anti-slop lexicon & burstiness linter
  python3 factory.py cwv [args...]         # Core Web Vitals DOM physics auditor
  python3 factory.py links [args...]       # PageRank internal link mesh analyzer
  python3 factory.py report [args...]      # Branded HTML / DOCX client report exporter
  python3 factory.py rank-rent [args...]   # DLA Kill Score, 4 Presets, PPL Offers, Paid CAC, Title Cloud & EMD guard
  python3 factory.py cluster [args...]     # Competitor CSV -> Geo-Intent Clusters -> INURL/INTITLE -> site_plan.json
  python3 factory.py dla-site [args...]    # 5-7 page AI-cited DTB or call-only PPL microsite + llms/agent.json builder
  python3 factory.py lead-diag [args...]   # Backward funnel, Double-CVR, dual-line rank trust & redacted link report
  python3 factory.py ai-seo-kit [args...]  # One-command pipeline: cluster -> dla-site -> schema/slop/RAG audit
  python3 factory.py mcp                   # Start native stdio MCP server (14 tools)
  python3 factory.py test                  # Run full isolated self_test.py suite
  python3 factory.py package [args...]     # Build & verify clean commercial release zip
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent

ROUTES: Dict[str, str] = {
    "init": "setup_wizard.py",
    "client": "client_manager.py",
    "audit": "audit_scorecard.py",
    "grade": "brutal_site_grader.py",
    "crawl": "engines/live_site_crawler.py",
    "dash": "agency_dashboard.py",
    "keywords": "free_keyword_miner.py",
    "generate": "generator_engine.py",
    "check": "compliance_gatekeeper.py",
    "schema": "engines/schema_factory.py",
    "schema-ast": "verify_schema_integrity.py",
    "discovery": "engines/sitemap_and_robots_architect.py",
    "hreflang": "engines/hreflang_and_international_engine.py",
    "migrate": "engines/redirect_migration_validator.py",
    "decay": "engines/content_decay_and_cannibalization.py",
    "rag-probe": "engines/rag_chunk_and_geo_probe.py",
    "paid": "engines/paid_media_architect.py",
    "tracking": "engines/tracking_and_analytics_auditor.py",
    "cro": "engines/cro_and_landing_auditor.py",
    "briefs": "engines/content_brief_and_calendar.py",
    "repurpose": "engines/multi_channel_repurposer.py",
    "email": "engines/lifecycle_email_and_outreach_builder.py",
    "proposal": "engines/agency_proposal_and_roi_forecaster.py",
    "diff": "engines/before_after_snapshot.py",
    "ci": "engines/ci_cd_templates.py",
    "slop": "engines/geo_anti_slop_sanitizer.py",
    "cwv": "core_web_vitals_auditor.py",
    "links": "internal_link_mesh_optimizer.py",
    "gsc": "gsc_regex_analyzer.py",
    "log-audit": "engines/server_log_auditor.py",
    "detox": "engines/toxic_backlink_and_detox.py",
    "report": "report_exporter.py",
    "rank-rent": "engines/rank_rent_niche_scorer.py",
    "cluster": "engines/ai_seo_cluster_planner.py",
    "dla-site": "engines/rank_rent_site_blueprint.py",
    "lead-diag": "engines/lead_gen_diagnostics.py",
    "mcp": "mcp_server.py",
    "test": "self_test.py",
    "package": "package_release.py",
}


def doctor() -> int:
    ver = (ROOT / "VERSION").read_text(encoding="utf-8").strip() if (ROOT / "VERSION").exists() else "3.2.0"
    print("=" * 72)
    print(f"  PORTABLE SEO, GEO & MARKETING AGENCY OS v{ver} — DOCTOR")
    print("=" * 72)
    print(f"  Python      : {sys.version.split()[0]} ({'OK' if sys.version_info >= (3, 9) else 'UPGRADE >=3.9'})")
    print(f"  Root Dir    : {ROOT}")
    print(f"  Commands    : {len(ROUTES)} routed modules")
    for mod, why in [("docx", "Word .docx report export"), ("PIL", "EXIF image geotagging"), ("brotli", ".br static asset compression")]:
        ok = importlib.util.find_spec(mod) is not None
        print(f"  Optional [{mod:<6}]: {'INSTALLED' if ok else 'not installed'} ({why})")
    print("  Core stdlib modules require ZERO pip installs.")
    print("=" * 72)
    return 0


def run_ai_seo_kit(args: List[str]) -> int:
    """One-command pipeline: competitor CSV -> clusters -> DTB/PPL site -> Schema/Slop checks."""
    if not args or "--out-dir" not in args:
        print(
            "Usage: python3 factory.py ai-seo-kit --input <kw.csv> --city '<City, ST>' --niche '<niche>' "
            "--primary-keyword '<kw>' --brand '<Brand>' --domain '<https://...>' --phone '<+1-...>' "
            "--strategy DTB|PPL --out-dir <dir>",
            file=sys.stderr,
        )
        return 2
    idx = args.index("--out-dir")
    out_dir = Path(args[idx + 1]).resolve()
    plan_dir = out_dir / "plan"
    site_dir = out_dir / "site"
    cluster_args = [*args[:idx], "--out-dir", str(plan_dir), *args[idx + 2 :]]
    if subprocess.run([sys.executable, str(ROOT / "engines/ai_seo_cluster_planner.py"), *cluster_args], check=False).returncode != 0:
        return 1
    if subprocess.run([sys.executable, str(ROOT / "engines/rank_rent_site_blueprint.py"), "--spec", str(plan_dir / "site_plan.json"), "--out-dir", str(site_dir)], check=False).returncode != 0:
        return 1
    if subprocess.run([sys.executable, str(ROOT / "engines/schema_factory.py"), "--lint-dir", str(site_dir)], check=False).returncode != 0:
        return 1
    if subprocess.run([sys.executable, str(ROOT / "engines/geo_anti_slop_sanitizer.py"), "--dir", str(site_dir), "--audit", "--strict"], check=False).returncode != 0:
        return 1
    print(f"[AI-SEO KIT COMPLETE] Plan: {plan_dir} | Site: {site_dir}")
    return 0


def main(argv: List[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd = args[0]
    if cmd == "doctor":
        return doctor()
    if cmd == "ai-seo-kit":
        return run_ai_seo_kit(args[1:])
    if cmd not in ROUTES:
        print(f"Unknown command '{cmd}'. Available: {', '.join(sorted(ROUTES))} doctor ai-seo-kit", file=sys.stderr)
        return 2
    target = ROOT / ROUTES[cmd]
    proc = subprocess.run([sys.executable, str(target), *args[1:]], check=False)
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
