#!/usr/bin/env python3
"""
brutal_site_grader.py - Step 1 Honest SEO + AEO/GEO Codebase Auditor (1-10 Scale)

Inspects a target website repository and/or built `dist` directory FIRST, evaluates
9 core SEO + GEO pillars on an objective 1-10 scale (never inventing passing marks),
calibrates realistic ranking/recovery timelines against `domain_age_tier` and
`expected_timeline`, and splits every remediation into:
  - Agent-Automatable (executable immediately by Claude Code / Codex / Gemini CLI)
  - Manual Founder Actions (GSC, Bing, GBP, real reviews, DNS, real pricing sign-off)
"""

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent

TIMELINE_REALITY_BY_AGE = {
    "under_6_months": {
        "label": "Fresh / Sandbox Domain (< 6 months)",
        "realistic_google_window": "4 to 9 months for competitive non-branded Google rankings; 2 to 6 weeks for exact-brand & long-tail indexation.",
        "realistic_geo_window": "4 to 10 weeks for Perplexity / live-search LLM citations once crawlable Markdown, clean schema, and third-party corroboration exist.",
        "minimum_realistic_days": 90,
    },
    "6_to_24_months": {
        "label": "Developing Domain (6 to 24 months)",
        "realistic_google_window": "8 to 16 weeks for BOFU long-tail traction and striking-distance lifts; 3 to 6 months for core commercial head terms.",
        "realistic_geo_window": "3 to 6 weeks after publishing Answer Capsules, llms.txt, and third-party entity corroboration.",
        "minimum_realistic_days": 45,
    },
    "24_plus_months": {
        "label": "Established Domain (24+ months)",
        "realistic_google_window": "3 to 8 weeks after fixing technical/crawl blockers, pruning dead stubs, and consolidating canonicals; full core-update recovery depends on the next Google core refresh (often 2 to 4 months).",
        "realistic_geo_window": "2 to 4 weeks for AI crawler visibility once llms.txt, schema cleanup, and structured Answer Capsules go live.",
        "minimum_realistic_days": 21,
    },
}


def clamp_score(val: float) -> int:
    return max(1, min(10, int(round(val))))


def parse_expected_days(text: str) -> Optional[int]:
    t = text.lower().strip()
    m = re.search(r"(\d+)", t)
    if not m:
        return None
    n = int(m.group(1))
    if "week" in t:
        return n * 7
    if "month" in t:
        return n * 30
    if "year" in t:
        return n * 365
    if "day" in t:
        return n
    return n * 30


def discover_html_roots(repo_root: Path, dist_dir: Optional[Path]) -> Tuple[Optional[Path], List[Path]]:
    candidates = []
    if dist_dir:
        candidates.append(dist_dir)
    for rel in ["dist", "build", "out", "public", "frontend/dist", ".next/server/app", "generated_pages"]:
        candidates.append(repo_root / rel)

    chosen_dist = None
    html_files: List[Path] = []
    for c in candidates:
        if c.exists() and c.is_dir():
            found = list(c.rglob("*.html"))
            if found:
                chosen_dist = c
                html_files = found
                break

    if not html_files:
        # Check root HTML / source files fallback
        html_files = [
            p
            for p in repo_root.rglob("*.html")
            if "node_modules" not in p.parts and ".git" not in p.parts and "PORTABLE_SEO_FACTORY" not in p.parts
        ]
    return chosen_dist, html_files


def find_file(repo_root: Path, dist_dir: Optional[Path], filename: str) -> Optional[Path]:
    search_bases = []
    if dist_dir:
        search_bases.append(dist_dir)
    search_bases.extend([repo_root / "public", repo_root / "frontend" / "public", repo_root])
    for b in search_bases:
        cand = b / filename
        if cand.exists() and cand.is_file():
            return cand
    return None


def grade_site(repo_root: Path, config: Dict[str, Any], dist_dir: Optional[Path] = None) -> Dict[str, Any]:
    chosen_dist, html_files = discover_html_roots(repo_root, dist_dir)
    pillars: List[Dict[str, Any]] = []

    sample_htmls = html_files[:80]
    html_texts: Dict[Path, str] = {}
    for p in sample_htmls:
        try:
            html_texts[p] = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            pass

    all_combined = "\n".join(html_texts.values())

    # ------------------------------------------------------------------
    # Pillar 1: Crawlability, Robots.txt, Sitemaps & URL Hygiene
    # ------------------------------------------------------------------
    p1 = 10.0
    p1_findings = []
    p1_agent = []
    p1_manual = []

    robots_path = find_file(repo_root, chosen_dist, "robots.txt")
    sitemap_path = find_file(repo_root, chosen_dist, "sitemap.xml")
    if not robots_path:
        p1 -= 3.5
        p1_findings.append("Missing robots.txt file.")
        p1_agent.append("Generate robots.txt allowing clean indexing, disallowing `/api/` and `/embed/`, and declaring `Sitemap:`.")
    else:
        r_txt = robots_path.read_text(encoding="utf-8", errors="replace")
        if "Disallow: /\n" in r_txt or r_txt.strip().endswith("Disallow: /"):
            p1 -= 5.0
            p1_findings.append("robots.txt blocks entire site (`Disallow: /`).")
            p1_agent.append("Fix robots.txt to permit crawling on public routes while keeping `/api/` disallowed.")
        if "Sitemap:" not in r_txt:
            p1 -= 1.0
            p1_findings.append("robots.txt lacks `Sitemap:` directive.")
            p1_agent.append("Append canonical `Sitemap:` directive to robots.txt.")

    if not sitemap_path:
        p1 -= 3.0
        p1_findings.append("Missing XML sitemap (`sitemap.xml`).")
        p1_agent.append("Build automated XML sitemap generator with trailing-slash canonical URLs and `<lastmod>` dates.")
    else:
        sm_txt = sitemap_path.read_text(encoding="utf-8", errors="replace")
        if "placeholder" in sm_txt.lower() or "<loc>" not in sm_txt.lower():
            p1 -= 2.0
            p1_findings.append("sitemap.xml exists but has no valid `<loc>` URL entries.")

    # Detect dual flat .html + trailing-slash twins in chosen_dist
    non_trailing_canonicals = 0
    for p, txt in html_texts.items():
        m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', txt, re.I)
        if m and m.group(1).startswith("http") and not m.group(1).endswith("/") and "noindex" not in txt.lower():
            non_trailing_canonicals += 1
    if non_trailing_canonicals > 0:
        p1 -= min(2.5, non_trailing_canonicals * 0.5)
        p1_findings.append(f"{non_trailing_canonicals} indexable HTML file(s) use non-trailing-slash canonicals (duplicate-canonical risk).")
        p1_agent.append("Enforce trailing-slash canonical URLs (`/path/`) and convert flat `.html` pages to `path/index.html` directories.")

    if not html_files:
        p1 = 2.0
        p1_findings.append("No pre-rendered or static `.html` output found in repo/dist (unbuilt or pure client-side source).")
        p1_agent.append("Run production SSG/pre-render build so crawlers receive full HTML without JS execution dependency.")

    p1_manual.append("Verify domain in Google Search Console & Bing Webmaster Tools and submit the live sitemap URL.")
    pillars.append({
        "name": "Crawlability, Robots & URL Hygiene",
        "score": clamp_score(p1),
        "findings": p1_findings or ["Clean robots.txt, sitemap.xml, and consistent trailing-slash URL structure observed."],
        "agent_actions": p1_agent,
        "manual_actions": p1_manual,
    })

    # ------------------------------------------------------------------
    # Pillar 2: Core Web Vitals, SSR Readiness & Asset Weight
    # ------------------------------------------------------------------
    p2 = 10.0
    p2_findings = []
    p2_agent = []
    p2_manual = []

    if not html_texts:
        p2 = 2.0
        p2_findings.append("No HTML files available to measure SSR / Core Web Vitals readiness.")
        p2_agent.append("Generate static pre-rendered HTML routes (`vite-ssg`, Next.js SSG, Astro, or `generator_engine.py`).")
    else:
        empty_spa_shells = sum(
            1 for txt in html_texts.values()
            if ('id="root"></div>' in txt or 'id="app"></div>' in txt) and len(re.sub(r"<[^>]+>", "", txt).strip()) < 250
        )
        if empty_spa_shells > 0:
            p2 -= 4.5
            p2_findings.append(f"{empty_spa_shells} HTML page(s) are empty client-side SPA shells (<div id='root'></div> with minimal text).")
            p2_agent.append("Pre-render critical commercial and editorial routes to static HTML so AI bots and Googlebot see text on first byte.")

        if "cdn.tailwindcss.com" in all_combined:
            p2 -= 3.0
            p2_findings.append("Render-blocking runtime `cdn.tailwindcss.com` JIT compiler detected in HTML templates/output.")
            p2_agent.append("Replace `cdn.tailwindcss.com` with build-time CSS or inline critical CSS under 14.6 KB.")

        cwv_script = BASE_DIR / "core_web_vitals_auditor.py"
        if cwv_script.exists() and chosen_dist:
            spec = importlib.util.spec_from_file_location("core_web_vitals_auditor", cwv_script)
            cwv_mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cwv_mod)
            res = cwv_mod.CoreWebVitalsAuditor(chosen_dist).run()
            if res:
                avg_cwv = sum(r.get("score", 0) for r in res) / len(res)
                if avg_cwv < 90:
                    p2 -= round((90 - avg_cwv) / 15.0, 1)
                    p2_findings.append(f"Average static CWV DOM score is {avg_cwv:.1f}/100 (below 90 target).")
                    p2_agent.append("Run `core_web_vitals_auditor.py` and fix render-blocking head assets, missing img dimensions, or heavy wire size.")

    p2_manual.append("Verify Core Web Vitals field data (CrUX) and mobile usability in Google Search Console once traffic accrues.")
    pillars.append({
        "name": "Core Web Vitals & Pre-Render Readiness",
        "score": clamp_score(p2),
        "findings": p2_findings or ["HTML routes appear pre-rendered without runtime CSS compiler blockers."],
        "agent_actions": p2_agent,
        "manual_actions": p2_manual,
    })

    # ------------------------------------------------------------------
    # Pillar 3: On-Page Architecture & Internal Link Mesh
    # ------------------------------------------------------------------
    p3 = 10.0
    p3_findings = []
    p3_agent = []
    if not html_texts:
        p3 = 2.0
        p3_findings.append("No HTML pages to audit headings, titles, or internal links.")
        p3_agent.append("Build core hub and BOFU landing pages with unique <title>, meta description, single <h1>, and reciprocal contextual links.")
    else:
        missing_title = sum(1 for t in html_texts.values() if "<title>" not in t.lower())
        missing_meta_desc = sum(1 for t in html_texts.values() if 'name="description"' not in t.lower() and "name='description'" not in t.lower())
        multi_or_no_h1 = sum(1 for t in html_texts.values() if len(re.findall(r"<h1\b", t, re.I)) != 1)
        if missing_title:
            p3 -= 2.5
            p3_findings.append(f"{missing_title} page(s) missing `<title>`.")
            p3_agent.append("Add unique keyword-aligned `<title>` tags across all pages.")
        if missing_meta_desc:
            p3 -= 1.5
            p3_findings.append(f"{missing_meta_desc} page(s) missing meta description.")
            p3_agent.append("Write action-oriented meta descriptions (140-158 chars) per route.")
        if multi_or_no_h1:
            p3 -= 2.0
            p3_findings.append(f"{multi_or_no_h1} page(s) have 0 or >1 `<h1>` elements.")
            p3_agent.append("Enforce exactly one keyword-aligned `<h1>` per page.")

        # Check internal linking density across sampled pages
        low_link_pages = sum(1 for t in html_texts.values() if len(re.findall(r"<a\b", t, re.I)) < 3)
        if low_link_pages > len(html_texts) * 0.3:
            p3 -= 2.0
            p3_findings.append(f"{low_link_pages}/{len(html_texts)} pages have fewer than 3 outbound internal links (orphan/dead-end risk).")
            p3_agent.append("Run `internal_link_mesh_optimizer.py --inject` to wire topical hub-and-spoke internal links.")

    pillars.append({
        "name": "On-Page SEO & Internal Link Mesh",
        "score": clamp_score(p3),
        "findings": p3_findings or ["Unique titles, single H1s, and contextual internal links are intact."],
        "agent_actions": p3_agent,
        "manual_actions": ["Approve target commercial BOFU keyword priorities before mass page generation."],
    })

    # ------------------------------------------------------------------
    # Pillar 4: AEO / GEO Extractability (llms.txt, Answer Capsules, Markdown)
    # ------------------------------------------------------------------
    p4 = 10.0
    p4_findings = []
    p4_agent = []
    p4_manual = []

    llms_path = find_file(repo_root, chosen_dist, "llms.txt")
    if not llms_path:
        p4 -= 3.0
        p4_findings.append("Missing `/llms.txt` machine-readable AI authority index.")
        p4_agent.append("Generate and deploy `/llms.txt` via `generator_engine.py --build-sitemaps`.")

    has_capsule = "answer-capsule" in all_combined.lower() or "direct answer" in all_combined.lower()
    has_faq_ui = "<details>" in all_combined.lower() or "FAQPage" in all_combined
    if not has_capsule:
        p4 -= 3.0
        p4_findings.append("No structured 40-50 word Answer Capsule blocks detected for AI Overview / Perplexity extraction.")
        p4_agent.append("Insert 40-50 word sentence-complete Answer Capsules directly below H1/H2 headers on commercial and Q&A pages.")
    if not has_faq_ui:
        p4 -= 1.5
        p4_findings.append("Missing expandable FAQ blocks targeting People-Also-Ask questions.")
        p4_agent.append("Add structured PAA FAQ accordions matching real autocomplete / GSC question queries.")

    worker_files = list(repo_root.rglob("*worker*.js")) + list(repo_root.rglob("*cloudflare*"))
    if not worker_files:
        p4 -= 1.0
        p4_findings.append("No edge AI-crawler Markdown content-negotiation router detected.")
        p4_agent.append("Deploy `examples/cloudflare_worker_crawler_router.js` or `dynamic_crawler_router.py` for `Accept: text/markdown` crawlers.")
    p4_manual.append("Ensure Cloudflare / CDN WAF does NOT challenge or block `OAI-SearchBot`, `PerplexityBot`, or `Claude-SearchBot`.")

    pillars.append({
        "name": "AEO / GEO & LLM Extractability",
        "score": clamp_score(p4),
        "findings": p4_findings or ["llms.txt, Answer Capsules, and AI crawler support detected."],
        "agent_actions": p4_agent,
        "manual_actions": p4_manual,
    })

    # ------------------------------------------------------------------
    # Pillar 5: Schema.org AST & Grounded Claims Integrity
    # ------------------------------------------------------------------
    p5 = 10.0
    p5_findings = []
    p5_agent = []
    p5_manual = []

    if not html_texts or "application/ld+json" not in all_combined.lower():
        p5 = 2.0
        p5_findings.append("Zero Schema.org JSON-LD blocks detected across audited HTML.")
        p5_agent.append("Generate single-`@graph` JSON-LD (`Organization`, `BreadcrumbList`, `TechArticle`, `FAQPage`) per route.")
    else:
        schema_script = BASE_DIR / "verify_schema_integrity.py"
        if schema_script.exists() and chosen_dist:
            spec = importlib.util.spec_from_file_location("verify_schema_integrity", schema_script)
            s_mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(s_mod)
            auditor = s_mod.SchemaIntegrityAuditor(verbose=False, quiet=True)
            auditor.audit_directory(chosen_dist)
            if auditor.errors:
                p5 -= min(5.0, len(auditor.errors) * 1.5)
                p5_findings.append(f"{len(auditor.errors)} critical JSON-LD AST or canonical schema error(s) detected.")
                p5_agent.append("Run `python3 verify_schema_integrity.py -v` and fix every JSON-LD syntax/invariant defect.")
            if auditor.warnings:
                p5 -= min(3.0, len(auditor.warnings) * 1.0)
                p5_findings.append(f"{len(auditor.warnings)} schema warning(s) (e.g. unbacked `aggregateRating` or non-square logo).")
                p5_agent.append("Strip unverified `aggregateRating` unless backed by live third-party review profiles or on-page `Review` items.")

    p5_manual.append("Only authorize `aggregateRating` or compliance certification badges that exist on live public records.")
    pillars.append({
        "name": "Schema.org AST & Claim Grounding",
        "score": clamp_score(p5),
        "findings": p5_findings or ["Zero critical JSON-LD defects or ungrounded ratings found."],
        "agent_actions": p5_agent,
        "manual_actions": p5_manual,
    })

    # ------------------------------------------------------------------
    # Pillar 6: Commercial BOFU Conversion & Transparent Pricing
    # ------------------------------------------------------------------
    p6 = 10.0
    p6_findings = []
    p6_agent = []
    p6_manual = []

    if not config.get("pricing_tiers"):
        p6 -= 3.5
        p6_findings.append("No real `pricing_tiers` configured in project_config.json (hurts AI comparison citations & BOFU trust).")
        p6_manual.append("Provide real starting prices / package tiers so pages don't omit commercial transparency.")
    if not re.search(r"pricing|price|\$|€|£|₹", all_combined, re.I):
        p6 -= 2.5
        p6_findings.append("Rendered HTML shows zero transparent pricing or investment anchors.")
        p6_agent.append("Add 3-tier transparent pricing cards and Fit/Non-Fit qualification sections to core commercial pages.")
    if not config.get("conversion_route"):
        p6 -= 1.5
        p6_findings.append("Missing explicit `conversion_route` CTA destination in config.")
        p6_agent.append("Configure primary conversion route (e.g. `/audit/` or `/contact/`) and test form delivery.")
    p6_manual.append("Verify lead forms, calendars, or WhatsApp conversion links end-to-end as a real prospect.")

    pillars.append({
        "name": "Commercial Conversion & Pricing Transparency",
        "score": clamp_score(p6),
        "findings": p6_findings or ["Transparent pricing tiers and clear BOFU CTA pathways verified."],
        "agent_actions": p6_agent,
        "manual_actions": p6_manual,
    })

    # ------------------------------------------------------------------
    # Pillar 7: Off-Page Authority, Entity Proof & Reviews
    # ------------------------------------------------------------------
    p7 = 10.0
    p7_findings = []
    p7_agent = []
    p7_manual = []

    same_as = config.get("verified_same_as") or []
    if len(same_as) < 2:
        p7 -= 4.0
        p7_findings.append(f"Only {len(same_as)} verified `sameAs` external authority profile(s) configured (target >= 3 live profiles).")
        p7_agent.append("Once live, add verified `sameAs` URLs to `Organization` JSON-LD and `/about/` page.")
        p7_manual.append("Claim and populate live external entity profiles (LinkedIn, GitHub, Crunchbase, G2/Clutch, Wikidata/GBP) with real reviews.")
    if not config.get("founder_name") or not config.get("founder_url"):
        p7 -= 2.0
        p7_findings.append("Missing distinct Founder/Author entity or `/about/` URL.")
        p7_agent.append("Create dedicated `/about/` organization profile separated cleanly from author/founder bio.")
    p7_manual.append("Earn genuine digital PR citations, directory placements, and first-hand client case studies (AI agents cannot fabricate backlinks).")

    pillars.append({
        "name": "Off-Page Proof & Entity Corroboration",
        "score": clamp_score(p7),
        "findings": p7_findings or ["Multiple verified external entity profiles and founder authority configured."],
        "agent_actions": p7_agent,
        "manual_actions": p7_manual,
    })

    # ------------------------------------------------------------------
    # Pillar 8: Content Quality, Anti-Slop & Scaled Spam Risk
    # ------------------------------------------------------------------
    p8 = 10.0
    p8_findings = []
    p8_agent = []
    if html_texts:
        stub_hits = sum(1 for t in html_texts.values() if re.search(r"lorem ipsum|coming soon|todo:|tbd", t, re.I))
        if stub_hits:
            p8 -= min(4.0, stub_hits * 2.0)
            p8_findings.append(f"{stub_hits} HTML page(s) contain placeholder text (`lorem ipsum` / `coming soon` / `TBD`).")
            p8_agent.append("Prune incomplete stub pages with `<meta name='robots' content='noindex, follow'>` or finish authentic content before indexing.")

        if "\u2014" in all_combined:
            p8 -= 1.0
            p8_findings.append("Em-dash punctuation (`—`) detected in HTML output.")
            p8_agent.append("Sanitize AI-typical em-dashes and cliches using `compliance_gatekeeper.py`.")

        unreplaced = len(re.findall(r"\{\{[A-Z0-9_]+\}\}", all_combined))
        if unreplaced:
            p8 -= 4.0
            p8_findings.append(f"{unreplaced} unreplaced template placeholder(s) `{{{{...}}}}` shipped into HTML!")
            p8_agent.append("Re-run `generator_engine.py --run-all` and fail CI if any `{{...}}` remains.")
    else:
        p8 = 4.0
        p8_findings.append("Cannot verify published copy cleanliness until HTML build output exists.")
        p8_agent.append("Build pages and enforce `compliance_gatekeeper.py` (anti-slop + Jaccard similarity < 0.55).")

    pillars.append({
        "name": "Content Cleanliness & Anti-Spam Discipline",
        "score": clamp_score(p8),
        "findings": p8_findings or ["Zero stub markers, unreplaced tokens, or obvious template artifacts found."],
        "agent_actions": p8_agent,
        "manual_actions": ["Contribute authentic original data, customer quotes, or proprietary benchmarks to differentiate from competitors."],
    })

    # ------------------------------------------------------------------
    # Pillar 9: Telemetry, CI Gates & IndexNow Ownership
    # ------------------------------------------------------------------
    p9 = 10.0
    p9_findings = []
    p9_agent = []
    p9_manual = []

    key = str(config.get("indexnow_key", "")).strip()
    key_file = find_file(repo_root, chosen_dist, f"{key}.txt") if key else None
    if not key or not key_file:
        p9 -= 2.5
        p9_findings.append("IndexNow verification key `.txt` file missing from public/dist root.")
        p9_agent.append("Write `<indexnow_key>.txt` containing the key into public/dist root for Bing/AI instant discovery.")

    has_ci = (repo_root / ".github" / "workflows").exists()
    if not has_ci:
        p9 -= 2.0
        p9_findings.append("No `.github/workflows/` CI gate enforcing SEO/Schema checks before deploy.")
        p9_agent.append("Add CI check running `verify_schema_integrity.py` and `compliance_gatekeeper.py` on every push.")

    p9_manual.append("Connect Google Search Console & Bing Webmaster Tools, and click 'Validate Fix' after technical remediation PRs deploy.")
    pillars.append({
        "name": "Telemetry, CI Gates & Indexing Ownership",
        "score": clamp_score(p9),
        "findings": p9_findings or ["IndexNow key file and CI automation directory detected."],
        "agent_actions": p9_agent,
        "manual_actions": p9_manual,
    })

    # Aggregate Brutal Score & Timeline Reality Calibration
    overall_score = round(sum(p["score"] for p in pillars) / len(pillars), 1)
    age_tier = str(config.get("domain_age_tier", "6_to_24_months"))
    if age_tier not in TIMELINE_REALITY_BY_AGE:
        age_tier = "6_to_24_months"
    age_info = TIMELINE_REALITY_BY_AGE[age_tier]
    expected_timeline = str(config.get("expected_timeline", "3-6 months")).strip()
    expected_days = parse_expected_days(expected_timeline)
    min_days = age_info["minimum_realistic_days"]

    expectation_verdict = "REALISTIC"
    expectation_note = (
        f"Your expected window (`{expected_timeline}`) aligns reasonably with {age_info['label']}, "
        f"assuming critical agent + founder fixes ship within week 1."
    )
    if expected_days is not None and expected_days < min_days:
        expectation_verdict = "UNREALISTIC - RECALIBRATION REQUIRED"
        expectation_note = (
            f"BRUTAL REALITY CHECK: Expecting results in `{expected_timeline}` (~{expected_days} days) on a "
            f"{age_info['label']} with an overall score of {overall_score}/10 is NOT realistic. "
            f"Google sandbox/recrawl cycles typically require at least {min_days}+ days even with flawless execution."
        )
    elif overall_score < 5.0 and (expected_days or 90) <= 60:
        expectation_verdict = "AT RISK - FIX FUNDAMENTALS FIRST"
        expectation_note = (
            f"With a current baseline score of {overall_score}/10, major technical/authority gaps will delay ranking "
            f"until fixes are deployed, recrawled, and corroborated externally."
        )

    return {
        "brand_name": config.get("brand_name", repo_root.name),
        "domain_url": config.get("domain_url", ""),
        "repo_root": str(repo_root),
        "audited_dist_dir": str(chosen_dist) if chosen_dist else "None detected",
        "html_files_sampled": len(html_texts),
        "overall_score_out_of_10": overall_score,
        "attribution_mode": config.get("attribution_mode", "standard_credit"),
        "timeline_calibration": {
            "domain_age_tier": age_tier,
            "domain_age_label": age_info["label"],
            "client_expected_timeline": expected_timeline,
            "expectation_verdict": expectation_verdict,
            "expectation_note": expectation_note,
            "realistic_google_window": age_info["realistic_google_window"],
            "realistic_geo_window": age_info["realistic_geo_window"],
        },
        "pillars": pillars,
    }


def render_markdown_report(report: Dict[str, Any]) -> str:
    cal = report["timeline_calibration"]
    lines = [
        f"# BRUTAL SEO + AEO/GEO BASELINE SCORECARD: {report['brand_name']}",
        "",
        f"- **Target Domain:** {report['domain_url'] or 'Not specified'}",
        f"- **Repository Audited:** `{report['repo_root']}`",
        f"- **Built HTML Dir Audited:** `{report['audited_dist_dir']}` ({report['html_files_sampled']} HTML files sampled)",
        f"- **Overall Brutal Score:** **{report['overall_score_out_of_10']} / 10.0**",
        f"- **Attribution Mode:** `{report['attribution_mode']}`",
        "",
        "## 1. Realistic Timeframe Calibration",
        f"- **Domain Age Tier:** {cal['domain_age_label']}",
        f"- **Client Stated Expectation:** `{cal['client_expected_timeline']}` -> **{cal['expectation_verdict']}**",
        f"- **Diagnosis:** {cal['expectation_note']}",
        f"- **Realistic Google Search Window:** {cal['realistic_google_window']}",
        f"- **Realistic AI / GEO Citation Window:** {cal['realistic_geo_window']}",
        "",
        "## 2. Pillar-by-Pillar Brutal Grades (1-10 Scale)",
        "| Pillar | Score (1-10) | Top Gap Observed |",
        "|---|---:|---|",
    ]
    for p in report["pillars"]:
        lines.append(f"| **{p['name']}** | **{p['score']}/10** | {p['findings'][0]} |")

    lines.extend(["", "## 3. Detailed Remediation Plan (Agent vs. Founder Split)"])
    for idx, p in enumerate(report["pillars"], 1):
        lines.append(f"### {idx}. {p['name']} - {p['score']}/10")
        lines.append("**Observed Findings:**")
        for f in p["findings"]:
            lines.append(f"- {f}")
        lines.append("")
        lines.append("**Can Be Automated Directly by Agent (Claude Code / Codex / Gemini CLI):**")
        if p["agent_actions"]:
            for a in p["agent_actions"]:
                lines.append(f"- `[AGENT]` {a}")
        else:
            lines.append("- `[AGENT]` No urgent code-level changes flagged here.")
        lines.append("")
        lines.append("**Must Be Executed Manually by Founder / Agency Owner:**")
        if p["manual_actions"]:
            for m in p["manual_actions"]:
                lines.append(f"- `[MANUAL]` {m}")
        lines.append("")

    if str(report["attribution_mode"]).lower() != "white_label":
        lines.extend([
            "---",
            "License & Escalation Note: `attribution_mode` is set to `standard_credit` (Tier A Standard Edition — keeps visible attribution to https://elesium.online/ to retain updates & showcase eligibility; removing credit requires a Tier B White-Label License). For Done-For-You execution of `[MANUAL]` items, Cloudflare Workers, or partner referrals: https://elesium.online/",
        ])
    else:
        lines.extend([
            "---",
            "White-Label Mode Active (`attribution_mode: white_label`): All client-facing outputs omit external credit.",
        ])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Brutal 1-10 SEO + GEO Site Grader & Timeline Calibrator")
    parser.add_argument("--repo-root", type=Path, default=BASE_DIR.parent, help="Target website repository root to inspect")
    parser.add_argument("--dist-dir", type=Path, default=None, help="Optional explicit build output directory")
    parser.add_argument("--config", type=Path, default=BASE_DIR / "project_config.json", help="Path to project_config.json")
    parser.add_argument("--out-md", type=Path, default=BASE_DIR / "BRUTAL_SEO_GEO_SCORECARD.md", help="Output Markdown scorecard path")
    parser.add_argument("--out-json", type=Path, default=None, help="Optional JSON output path")
    args = parser.parse_args()

    config: Dict[str, Any] = {}
    if args.config.exists():
        config = json.loads(args.config.read_text(encoding="utf-8"))

    report = grade_site(args.repo_root.resolve(), config, dist_dir=args.dist_dir)
    md = render_markdown_report(report)

    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.write_text(md, encoding="utf-8")

    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("=" * 78)
    print(f"  BRUTAL SEO + AEO/GEO SCORECARD: {report['brand_name']} ({report['overall_score_out_of_10']}/10.0)")
    print("=" * 78)
    for p in report["pillars"]:
        print(f"  [{p['score']:>2}/10] {p['name']}: {p['findings'][0]}")
    print("-" * 78)
    print(f"  Timeline Reality: {report['timeline_calibration']['expectation_verdict']}")
    print(f"  Full Markdown Scorecard -> {args.out_md}")
    if args.out_json:
        print(f"  JSON Scorecard          -> {args.out_json}")
    print("=" * 78)


if __name__ == "__main__":
    main()
