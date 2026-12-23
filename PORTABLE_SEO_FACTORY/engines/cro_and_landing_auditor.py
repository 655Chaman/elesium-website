#!/usr/bin/env python3
"""
cro_and_landing_auditor.py - Landing Page CRO Heuristic Auditor & A/B Statistics Engine (v3.0)

Combines two essential conversion-optimization agency workflows in pure Python stdlib:
  1. 12-Point Deterministic Landing Page CRO Audit (`--html <file>`)
     Checks: H1 clarity, CTA presence & above-the-fold position, form friction,
     pricing/transparency cues, social proof, risk reversal, mobile viewport,
     readability (Flesch-Kincaid Grade), trust/legal links, objection/FAQ handling,
     visual reserve (`width`/`height`), and sticky/bottom CTA repetition.
  2. Frequentist A/B Test Analyzer & Sample Size Planner (`--ab`)
     Computes required sample size per variant, conversion rates, relative lift,
     two-proportion z-score, exact two-sided p-value, 95% CI, and Chi-Square
     Sample Ratio Mismatch (SRM) guard.

Usage:
  python3 engines/cro_and_landing_auditor.py --html index.html --json
  python3 engines/cro_and_landing_auditor.py --ab --c-vis 5000 --c-conv 120 --t-vis 5000 --t-conv 165 --json
  python3 engines/cro_and_landing_auditor.py --sample-size --baseline 0.03 --mde 0.20 --json
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def count_syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    groups = re.findall(r"[aeiouy]{1,2}", w)
    return max(1, len(groups))


def flesch_kincaid_grade(text: str) -> float:
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    words = re.findall(r"[A-Za-z]+", text)
    if not sentences or not words:
        return 0.0
    syllables = sum(count_syllables(w) for w in words)
    fk = 0.39 * (len(words) / len(sentences)) + 11.8 * (syllables / len(words)) - 15.59
    return round(max(0.0, fk), 1)


def audit_landing_html(html_path: Path) -> Dict[str, Any]:
    raw = html_path.read_text(encoding="utf-8", errors="replace")
    lower = raw.lower()
    body_m = re.search(r"<body[^>]*>(.*)</body>", raw, re.I | re.S)
    body = body_m.group(1) if body_m else raw
    text_only = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", body, flags=re.I | re.S)
    plain = re.sub(r"<[^>]+>", " ", text_only)
    plain = re.sub(r"\s+", " ", plain).strip()

    first_third = body[: max(1, len(body) // 3)].lower()
    h1_m = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.I | re.S)
    h1_text = re.sub(r"<[^>]+>", "", h1_m.group(1)).strip() if h1_m else ""
    form_fields = len(re.findall(r"<(?:input|select|textarea)\b(?![^>]*type=[\"'](?:hidden|submit|button|range)[\"'])", body, re.I))
    cta_re = r"(book|schedule|start|get\s+started|request|claim|try|buy|audit|demo|contact|apply|quote)"
    cta_matches = re.findall(r"<(?:a|button)\b[^>]*>[^<]*" + cta_re + r"[^<]*</(?:a|button)>", body, re.I)
    cta_above_fold = bool(re.search(r"<(?:a|button)\b[^>]*>[^<]*" + cta_re, first_third, re.I))
    fk_grade = flesch_kincaid_grade(plain)

    checks: List[Dict[str, Any]] = []
    score = 0

    def check(name: str, ok: bool, pts: int, note: str) -> None:
        nonlocal score
        if ok:
            score += pts
        checks.append({"heuristic": name, "passed": ok, "points": pts, "recommendation": "" if ok else note})

    check("Clear Single H1 Headline", len(re.findall(r"<h1\b", body, re.I)) == 1 and 3 <= len(h1_text.split()) <= 14, 12, "Use one crisp H1 (3-14 words) stating the primary outcome.")
    check("Above-the-Fold Primary CTA", cta_above_fold, 12, "Place the primary action button/link in the top third of the DOM.")
    check("Multiple CTA Touchpoints", len(cta_matches) >= 2, 8, "Repeat the primary CTA after proof/pricing/FAQ sections.")
    check("Low-Friction Form (<= 5 fields)", form_fields <= 5, 10, f"Detected {form_fields} visible form inputs; trim to <= 5 or use 2-step progressive capture.")
    check("Pricing / Cost Transparency", bool(re.search(r"(\$|€|£|₹|pricing|tier|per month|/mo|fixed fee)", lower)), 8, "Add transparent starting price ranges or anchor tiers to pre-qualify buyers.")
    check("Risk Reversal / Guarantee", bool(re.search(r"(guarantee|refund|cancel anytime|no lock-in|shadow mode|trial|risk-free|sla)", lower)), 8, "Add an honest risk-reversal clause near the primary CTA.")
    check("Social Proof / Evidence Proximity", bool(re.search(r"(case study|testimonial|client|trusted by|benchmark|results|roi|review)", lower)), 10, "Add real verifiable proof points near conversion CTAs.")
    check("Objection / FAQ Coverage", bool(re.search(r"(faq|frequently asked|not right for|trade-off|how long|what if)", lower)), 8, "Include 4-6 real buyer objections + honest 'not right for you' fit criteria.")
    check("Mobile Viewport Meta Present", 'name="viewport"' in lower or "name='viewport'" in lower, 8, "Add `<meta name='viewport' content='width=device-width, initial-scale=1.0'>`.")
    check("Readable Copy (FK Grade <= 13)", 0.0 < fk_grade <= 13.0, 6, f"Flesch-Kincaid grade is {fk_grade}; shorten long sentences for scannability.")
    check("Trust & Legal Links (Privacy/Terms)", ("privacy" in lower and "terms" in lower), 5, "Link Privacy Policy and Terms in the footer to preserve paid-ad & buyer trust.")
    check("Visual Dimension Reserves", not bool(re.search(r"<img\b(?![^>]*\bwidth=)(?![^>]*\bheight=)", body, re.I)), 5, "Add explicit `width` and `height` on `<img>` tags to prevent CLS.")

    return {
        "file": str(html_path),
        "score_100": score,
        "grade": "A" if score >= 85 else ("B" if score >= 70 else ("C" if score >= 50 else "D")),
        "h1": h1_text,
        "word_count": len(plain.split()),
        "form_field_count": form_fields,
        "cta_count": len(cta_matches),
        "flesch_kincaid_grade": fk_grade,
        "checks": checks,
    }


def analyze_ab_test(c_vis: int, c_conv: int, t_vis: int, t_conv: int, alpha: float = 0.05) -> Dict[str, Any]:
    if c_vis <= 0 or t_vis <= 0:
        raise ValueError("Visitor counts must be positive integers.")
    p_c = c_conv / c_vis
    p_t = t_conv / t_vis
    p_pool = (c_conv + t_conv) / (c_vis + t_vis)
    se = math.sqrt(p_pool * (1.0 - p_pool) * (1.0 / c_vis + 1.0 / t_vis))
    z = (p_t - p_c) / se if se > 0 else 0.0
    p_val = 2.0 * (1.0 - norm_cdf(abs(z)))
    rel_lift = ((p_t - p_c) / p_c * 100.0) if p_c > 0 else 0.0

    se_unpooled = math.sqrt((p_c * (1.0 - p_c) / c_vis) + (p_t * (1.0 - p_t) / t_vis))
    ci_low = (p_t - p_c) - 1.96 * se_unpooled
    ci_high = (p_t - p_c) + 1.96 * se_unpooled

    # Chi-Square Sample Ratio Mismatch (SRM) assuming 50/50 split
    expected = (c_vis + t_vis) / 2.0
    chi2_srm = ((c_vis - expected) ** 2 + (t_vis - expected) ** 2) / expected
    srm_p_val = math.erfc(math.sqrt(chi2_srm / 2.0))
    srm_detected = srm_p_val < 0.001

    return {
        "control_rate_pct": round(p_c * 100, 3),
        "treatment_rate_pct": round(p_t * 100, 3),
        "absolute_lift_pct_pts": round((p_t - p_c) * 100, 3),
        "relative_lift_pct": round(rel_lift, 2),
        "ci_95_abs_pct_pts": [round(ci_low * 100, 3), round(ci_high * 100, 3)],
        "z_score": round(z, 4),
        "p_value": round(p_val, 6),
        "statistically_significant": (p_val < alpha) and not srm_detected,
        "alpha": alpha,
        "srm_chi2": round(chi2_srm, 3),
        "srm_p_value": round(srm_p_val, 6),
        "srm_detected_invalid_split": srm_detected,
        "verdict": (
            "INVALID_SRM_DETECTED"
            if srm_detected
            else ("SHIP_TREATMENT" if (p_val < alpha and p_t > p_c) else ("KEEP_CONTROL" if (p_val < alpha and p_t < p_c) else "INCONCLUSIVE_NEED_MORE_DATA"))
        ),
    }


def plan_sample_size(baseline_rate: float, relative_mde: float, alpha: float = 0.05, power: float = 0.80) -> Dict[str, Any]:
    p1 = max(0.0005, min(0.99, baseline_rate))
    p2 = max(0.0005, min(0.99, p1 * (1.0 + relative_mde)))
    z_alpha = 1.96 if abs(alpha - 0.05) < 0.005 else (2.576 if alpha <= 0.01 else 1.645)
    z_beta = 0.8416 if abs(power - 0.80) < 0.02 else (1.2816 if power >= 0.90 else 0.5244)
    p_bar = (p1 + p2) / 2.0
    n_per_var = ((z_alpha * math.sqrt(2 * p_bar * (1 - p_bar)) + z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) / (p2 - p1)) ** 2
    n_int = int(math.ceil(n_per_var))
    return {
        "baseline_rate_pct": round(p1 * 100, 2),
        "target_rate_pct": round(p2 * 100, 2),
        "relative_mde_pct": round(relative_mde * 100, 1),
        "alpha": alpha,
        "power": power,
        "sample_per_variant": n_int,
        "total_sample_required": n_int * 2,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Landing Page CRO Auditor & A/B Test Statistics Engine")
    parser.add_argument("--html", type=Path, default=None, help="HTML file to audit for CRO heuristics")
    parser.add_argument("--ab", action="store_true", help="Run A/B two-proportion z-test + SRM guard")
    parser.add_argument("--c-vis", type=int, default=0)
    parser.add_argument("--c-conv", type=int, default=0)
    parser.add_argument("--t-vis", type=int, default=0)
    parser.add_argument("--t-conv", type=int, default=0)
    parser.add_argument("--sample-size", action="store_true", help="Compute required sample size per variant")
    parser.add_argument("--baseline", type=float, default=0.03)
    parser.add_argument("--mde", type=float, default=0.20, help="Relative Minimum Detectable Effect (e.g. 0.20 = +20%)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    out: Dict[str, Any] = {}
    if args.html:
        out["cro_audit"] = audit_landing_html(args.html)
    if args.ab:
        out["ab_test"] = analyze_ab_test(args.c_vis, args.c_conv, args.t_vis, args.t_conv)
    if args.sample_size:
        out["sample_size_plan"] = plan_sample_size(args.baseline, args.mde)
    if not out:
        print("Error: supply --html, --ab, or --sample-size.", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(out, indent=2))
    else:
        if "cro_audit" in out:
            ca = out["cro_audit"]
            print(f"[CRO AUDIT] {ca['file']} -> {ca['score_100']}/100 (Grade {ca['grade']}) | FK={ca['flesch_kincaid_grade']} | CTAs={ca['cta_count']} | Inputs={ca['form_field_count']}")
        if "ab_test" in out:
            ab = out["ab_test"]
            print(f"[A/B TEST] {ab['verdict']} | Control={ab['control_rate_pct']}% vs Test={ab['treatment_rate_pct']}% | Lift={ab['relative_lift_pct']}% | p={ab['p_value']} | SRM={ab['srm_detected_invalid_split']}")
        if "sample_size_plan" in out:
            sp = out["sample_size_plan"]
            print(f"[SAMPLE SIZE] {sp['sample_per_variant']:,} / variant ({sp['total_sample_required']:,} total) for {sp['baseline_rate_pct']}% -> {sp['target_rate_pct']}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
