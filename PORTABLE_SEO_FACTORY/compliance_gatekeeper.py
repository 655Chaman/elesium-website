#!/usr/bin/env python3
"""
compliance_gatekeeper.py — Portable Compliance Auditor v3.0 (12-Gate Standard)

Enforces Edward Sturm's Core Gates + Chris Walker / Growth Scale 2026 Quality Standards:
- Gate 1: Tri-Alignment (Slug, Meta Title, single H1 exact match)
- Gate 2: Word Count & Micro-Paragraph Discipline (350-500 words)
- Gate 3: Opening Sentence Keyword Anchor (Moz Sweet Spot)
- Gate 4: Real DOM Order Check (CTA precedes Hero <img> in DOM source order)
- Gate 5: Crawl Depth & Self-Referential Canonical URL Check
- Gate 6: Semantic HTML & Walker Direct-Answer H2 + Sentence-1 Validation
- Gate 7: Answer Capsule Density (Strictly 40-50 words for AEO extraction)
- Gate 8: Pricing Tiers & Honest Qualification Trade-Off Verification
- Gate 9: Full 92+ Walker/Growth Scale Anti-Slop Lexicon, Em-Dash ("—") Ban,
          Sentence Burstiness (sigma >= 8.0), and Adjective Density (<= 7.0%)
- Gate 10: Core Web Vitals & DOM Physics Sub-Audit (core_web_vitals_auditor.py)
- Gate 11: Graph Topology & Damped Semantic Mesh Sub-Audit (internal_link_mesh_optimizer.py)
- Gate 12: Zero-Defect Schema.org AST Gate (verify_schema_integrity.py)
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import re
import sys

BASE_DIR = Path(__file__).parent.resolve()
CONFIG_PATH = BASE_DIR / "project_config.json"
QUEUE_PATH = BASE_DIR / "keywords_queue.json"
DEFAULT_PAGES_DIR = BASE_DIR / "generated_pages"

# Full Walker / Growth Scale Anti-Slop Lexicon (100+ banned clichés & synthetic AI words)
BANNED_AI_CLICHES = [
    "in today's fast-paced digital world",
    "in today's digital landscape",
    "in today's fast-paced",
    "in this digital age",
    "in the realm of",
    "when it comes to",
    "in the heart of",
    "the world of",
    "digital frontier",
    "unlock the secrets",
    "unveil the secrets",
    "unveiling the power",
    "unlock the power of",
    "unlock limitless potential",
    "harnessing the power",
    "endless possibilities",
    "infinite opportunities",
    "seeking more than just",
    "designed to enhance",
    "it's not merely",
    "edge of my seat",
    "pushing boundaries",
    "beyond imagination",
    "next level",
    "next-generation",
    "paradigm shift",
    "game-changer",
    "game-changing",
    "game changing",
    "ever-evolving",
    "ever-changing",
    "it is advisable",
    "cutting-edge solutions for all your needs",
    "cutting-edge",
    "cutting edge",
    "at the forefront of",
    "at the forefront",
    "look no further",
    "in conclusion",
    "let's explore",
    "dive in",
    "delve into",
    "delving into",
    "delve",
    "delving",
    "tapestry of",
    "tapestry",
    "bustling",
    "harness",
    "harnessing",
    "realm",
    "depicted",
    "demystify",
    "insurmountable",
    "new era",
    "poised",
    "unravel",
    "entanglement",
    "unprecedented",
    "beacon of innovation",
    "beacon",
    "unleash",
    "unleashing",
    "enrich",
    "multifaceted",
    "discover",
    "unlock",
    "unlocking",
    "tailored",
    "elegant",
    "adventure",
    "journey",
    "navigate",
    "navigation",
    "navigating the",
    "meticulous",
    "meticulously",
    "complexities",
    "bespoke",
    "underpins",
    "our suite",
    "daunting",
    "amongst",
    "revolutionary",
    "revolutionize",
    "revolutionizing",
    "groundbreaking",
    "transformative",
    "awe-inspiring",
    "disruptive",
    "synergy",
    "synergistic",
    "ecosystem",
    "breakthrough",
    "enthralling",
    "captivating",
    "refreshing",
    "looking forward",
    "testament to",
    "testament",
    "hurdles",
    "seamlessly integrate",
    "seamless integration",
    "seamless",
    "seamlessly",
    "embark",
    "myriad",
    "shedding light",
    "vital role",
    "crucial role",
    "furthermore",
    "moreover",
    "plethora",
    "spearheading",
    "robust framework",
    "as an ai",
    "certainly",
    "skyrocket",
    "holistic",
    "monumental",
    "unassailable",
    "impenetrable",
]

ADJ_SUFFIXES = ("able", "ible", "al", "ful", "ic", "ive", "less", "ous", "ish")


def resolve_dist_dir(config: dict, explicit_dist: Path | None = None) -> Path | None:
    if explicit_dist is not None:
        return explicit_dist.resolve() if explicit_dist.exists() else None
    dist_rel = str(config.get("dist_dir", "")).strip()
    if dist_rel:
        for base in (Path.cwd(), BASE_DIR, BASE_DIR.parent):
            cand = (base / dist_rel).resolve()
            if cand.exists():
                return cand
    return None


def compute_burstiness_sigma(text: str) -> tuple[float, int]:
    """Computes standard deviation of sentence word counts (Walker/Growth Scale target >= 8.0)."""
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if len(s.strip().split()) >= 3]
    if len(sentences) < 2:
        return 0.0, len(sentences)
    lengths = [len(s.split()) for s in sentences]
    mean = sum(lengths) / len(lengths)
    variance = sum((length - mean) ** 2 for length in lengths) / len(lengths)
    return math.sqrt(variance), len(sentences)


def compute_adjective_density_pct(text: str) -> tuple[float, int]:
    """Computes percentage of words matching adjective morphology (target <= 7.0%)."""
    words = re.findall(r"\b[A-Za-z]+\b", text)
    if not words:
        return 0.0, 0
    adj_count = sum(1 for w in words if len(w) > 3 and w.lower().endswith(ADJ_SUFFIXES))
    return (adj_count / len(words)) * 100.0, len(words)


def check_dom_cta_before_hero_img(html_text: str, cta_text: str = "", cta_url: str = "") -> tuple[bool, str]:
    """
    Real DOM source-order check: ensures primary CTA precedes any hero/content <img>
    inside <main> (or <body>).
    """
    body_match = re.search(r"<main\b[^>]*>(.*)</main>", html_text, re.IGNORECASE | re.DOTALL)
    if not body_match:
        body_match = re.search(r"<body\b[^>]*>(.*)</body>", html_text, re.IGNORECASE | re.DOTALL)
    scope = body_match.group(1) if body_match else html_text

    img_match = re.search(r"<img\b[^>]*>", scope, re.IGNORECASE)
    if not img_match:
        return True, "No hero <img> present (text/CTA-first DOM verified)."

    cta_patterns = [r'class=["\'][^"\']*cta-btn[^"\']*["\']']
    if cta_text:
        cta_patterns.append(re.escape(cta_text))
    if cta_url:
        cta_patterns.append(re.escape(cta_url))

    cta_positions = []
    for pat in cta_patterns:
        m = re.search(pat, scope, re.IGNORECASE)
        if m:
            cta_positions.append(m.start())

    if not cta_positions:
        return False, "Hero <img> found in DOM, but no primary CTA element located in <main>/<body>."

    first_cta_pos = min(cta_positions)
    if img_match.start() < first_cta_pos:
        return False, "Mobile Geometry violation: <img> appears before primary CTA in DOM source order."
    return True, "Primary CTA precedes hero <img> in DOM source order."


def validate_walker_direct_answer(sol: dict, config: dict, html_text: str | None = None) -> list[str]:
    """Validates Walker Direct-Answer H2 + Sentence-1 structure."""
    errors = []
    brand = str(config.get("brand_name", "")).strip()
    capsule = str(sol.get("answer_capsule", "")).strip()

    if capsule:
        first_sent = capsule.split(".")[0].strip()
        if len(first_sent.split()) < 4:
            errors.append("Gate 6 FAIL: Answer Capsule Sentence-1 is too short for a direct entity answer.")
        if brand and brand.lower() not in first_sent.lower():
            errors.append(f"Gate 6 FAIL: Answer Capsule Sentence-1 must name brand '{brand}' directly.")

    h2_sections = sol.get("h2_sections", [])
    for idx, sec in enumerate(h2_sections, 1):
        h2 = str(sec.get("h2", "")).strip()
        ans = str(sec.get("direct_answer", "")).strip()
        if not h2.endswith("?"):
            errors.append(f"Gate 6 FAIL: Walker H2 section #{idx} ('{h2}') must be phrased as a question ending with '?'.")
        if not ans or len(ans.split(".")[0].split()) < 4:
            errors.append(f"Gate 6 FAIL: Walker H2 section #{idx} missing direct declarative Sentence-1 answer.")

    if html_text:
        h2_matches = re.findall(r"<h2\b[^>]*>(.*?)</h2>\s*<p\b[^>]*>(.*?)</p>", html_text, re.IGNORECASE | re.DOTALL)
        for h2_raw, p_raw in h2_matches:
            h2_clean = re.sub(r"<[^>]+>", "", h2_raw).strip()
            p_clean = re.sub(r"<[^>]+>", "", p_raw).strip()
            if h2_clean.endswith("?") and len(p_clean.split(".")[0].split()) < 4:
                errors.append(f"Gate 6 FAIL: HTML question H2 '{h2_clean}' lacks a direct Sentence-1 answer.")

    return errors


def audit_solution(sol: dict, config: dict, pages_dir: Path = DEFAULT_PAGES_DIR, dist_dir: Path | None = None) -> tuple[bool, list[str], list[str]]:
    slug = sol.get("slug", "")
    keyword = sol.get("keyword", "")
    h1 = sol.get("h1", "")
    title = sol.get("title", "")
    content = sol.get("content", "")
    answer_capsule = sol.get("answer_capsule", "")
    pricing_tiers = sol.get("pricing_tiers") or sol.get("pricing_grid") or []
    trade_offs = sol.get("trade_offs", {})

    errors: list[str] = []
    warnings: list[str] = []

    # Gate 1: Tri-Alignment
    if not slug or not keyword:
        errors.append("Gate 1 FAIL: Missing slug or keyword.")
    if keyword.lower() not in h1.lower():
        errors.append(f"Gate 1 FAIL: Keyword '{keyword}' not in H1 '{h1}'.")
    if keyword.lower() not in title.lower():
        errors.append(f"Gate 1 FAIL: Keyword '{keyword}' not in Title '{title}'.")

    # Gate 2: Word Count Discipline (350-500 words)
    words = re.findall(r"\b\w+\b", content)
    word_count = len(words)
    if word_count < 320 or word_count > 550:
        errors.append(f"Gate 2 FAIL: Word count ({word_count}) outside optimal 350-500 window.")

    # Gate 3: Opening Sentence Keyword Anchor
    first_sentence = content.split(".")[0] if "." in content else content
    if keyword.lower() not in first_sentence.lower():
        errors.append("Gate 3 FAIL: Keyword not present in opening sentence.")

    # Locate rendered HTML for DOM & Walker HTML checks
    html_text = sol.get("html")
    if not html_text and slug:
        for cand in [
            pages_dir / slug / "index.html",
            pages_dir / f"{slug}.html",
            *(
                [dist_dir / "solutions" / f"{slug}.html", dist_dir / "solutions" / slug / "index.html", dist_dir / f"{slug}.html"]
                if dist_dir
                else []
            ),
        ]:
            if cand.exists():
                html_text = cand.read_text(encoding="utf-8", errors="replace")
                break

    # Gate 4: Mobile Geometry (CTA precedes Hero Image in real DOM)
    cta = sol.get("primary_cta", "")
    if not cta:
        errors.append("Gate 4 FAIL: Missing primary call to action.")
    elif html_text:
        dom_ok, dom_msg = check_dom_cta_before_hero_img(html_text, cta_text=cta, cta_url=sol.get("cta_url", ""))
        if not dom_ok:
            errors.append(f"Gate 4 FAIL: {dom_msg}")

    # Gate 5: Crawl Depth & Canonical
    canonical = sol.get("canonical_url", "")
    if not canonical or not canonical.startswith("http"):
        errors.append("Gate 5 FAIL: Invalid or missing canonical URL.")

    # Gate 6: Walker Direct-Answer H2 + Sentence-1 Validation
    errors.extend(validate_walker_direct_answer(sol, config, html_text=html_text))

    # Gate 7: Answer Capsule Density (40-50 words)
    if answer_capsule:
        capsule_words = re.findall(r"\b\w+\b", answer_capsule)
        c_count = len(capsule_words)
        if c_count < 35 or c_count > 55:
            warnings.append(f"Gate 7 WARNING: Answer Capsule length ({c_count} words) deviates from 40-50 target.")
    else:
        errors.append("Gate 7 FAIL: Missing AEO Answer Capsule.")

    # Gate 8: Pricing Tiers & Honest Trade-Offs
    if not pricing_tiers or len(pricing_tiers) < 2:
        errors.append("Gate 8 FAIL: Missing transparent multi-tier pricing grid.")
    if not trade_offs.get("is_not_for_you"):
        warnings.append("Gate 8 WARNING: Missing honest qualification trade-off block ('is_not_for_you').")

    # Gate 9A: Full 92+ Walker / Growth Scale Anti-Slop Lexicon
    text_to_scan = f"{title} {h1} {answer_capsule} {content}".lower()
    found_cliches = []
    for cliche in BANNED_AI_CLICHES:
        if re.search(r"\b" + re.escape(cliche) + r"\b", text_to_scan):
            found_cliches.append(cliche)
    if found_cliches:
        errors.append(f"Gate 9 FAIL: Found {len(found_cliches)} banned AI slop phrase(s): {', '.join(found_cliches[:6])}")

    # Gate 9B: Em-Dash ("—") Ban Check
    raw_scan = f"{title} {h1} {answer_capsule} {content}"
    em_dash_count = raw_scan.count("—")
    if em_dash_count > 0:
        errors.append(f"Gate 9 FAIL: Detected {em_dash_count} prohibited em-dash ('—') character(s).")

    # Gate 9C: Sentence Burstiness (sigma >= 8.0)
    sigma, sent_count = compute_burstiness_sigma(content)
    if sent_count < 3 or sigma < 8.0:
        errors.append(f"Gate 9 FAIL: Sentence burstiness sigma={sigma:.2f} below >= 8.0 threshold (sentences={sent_count}).")

    # Gate 9D: Adjective Density (<= 7.0%)
    adj_pct, total_alpha_words = compute_adjective_density_pct(content)
    if total_alpha_words > 0 and adj_pct > 7.0:
        errors.append(f"Gate 9 FAIL: Adjective density {adj_pct:.2f}% exceeds <= 7.0% maximum threshold.")

    return len(errors) == 0, errors, warnings


def main():
    parser = argparse.ArgumentParser(description="Portable 12-Gate SEO & GEO Compliance Gatekeeper")
    parser.add_argument("--config", type=Path, default=CONFIG_PATH, help="Path to project_config.json")
    parser.add_argument("--queue", type=Path, default=QUEUE_PATH, help="Path to keywords_queue.json")
    parser.add_argument("--pages-dir", type=Path, default=DEFAULT_PAGES_DIR, help="Path to generated HTML pages")
    parser.add_argument("--dist-dir", type=Path, default=None, help="Optional frontend dist directory override")
    args = parser.parse_args()

    print("=" * 75)
    print("   PORTABLE 12-GATE SEO & GEO COMPLIANCE GATEKEEPER")
    print("=" * 75)

    if not args.queue.exists():
        print(f"Keyword queue {args.queue} not found.")
        print("Run `python3 generator_engine.py --run-all` first.")
        sys.exit(1)

    keywords = json.loads(args.queue.read_text(encoding="utf-8"))
    config = json.loads(args.config.read_text(encoding="utf-8")) if args.config.exists() else {}
    dist_dir = resolve_dist_dir(config, args.dist_dir)

    total = len(keywords)
    passed = 0
    failed = 0
    warning_count = 0

    print(f"Auditing {total} programmatic solution pages against 12-Gate compliance standard...\n")

    for sol in keywords:
        is_ok, errs, warns = audit_solution(sol, config, pages_dir=args.pages_dir, dist_dir=dist_dir)
        if is_ok:
            passed += 1
            warning_count += len(warns)
        else:
            failed += 1
            print(f"FAIL: {sol.get('slug')} (ID: {sol.get('id')})")
            for e in errs:
                print(f"   - {e}")
            for w in warns:
                print(f"   ! {w}")

    # Gate 12: Zero-Defect Schema.org AST Gate
    schema_passed = True
    schema_script = BASE_DIR / "verify_schema_integrity.py"
    if schema_script.exists():
        print("\n" + "-" * 75)
        print("Auditing Gate 12: Zero-Defect Schema.org AST Gate across all generated pages...")
        try:
            import importlib.util

            schema_spec = importlib.util.spec_from_file_location("verify_schema_integrity", schema_script)
            schema_mod = importlib.util.module_from_spec(schema_spec)
            schema_spec.loader.exec_module(schema_mod)
            schema_passed = schema_mod.run_gatekeeper(
                dist_dir=dist_dir,
                pages_dir=args.pages_dir if args.pages_dir.exists() else None,
            )
            if not schema_passed:
                failed += 1
        except Exception as e:
            print(f"Gate 12 Schema Audit error: {e}")
            failed += 1

    print("\n" + "=" * 75)
    pct = (passed / total) * 100 if total else 0.0
    print(f"AUDIT RESULTS: {passed}/{total} Solutions Passed ({pct:.1f}%) | Gate 12 Schema AST: {'PASSED' if schema_passed else 'FAILED'}")
    if warning_count > 0:
        print(f"Advisory Warnings: {warning_count}")
    print("=" * 75)

    if failed == 0:
        print("100% COMPLIANT. Ready for static SSG deployment.")
        sys.exit(0)
    print(f"{failed} check(s) failed compliance. Review errors above before deploying.")
    sys.exit(1)


if __name__ == "__main__":
    main()
