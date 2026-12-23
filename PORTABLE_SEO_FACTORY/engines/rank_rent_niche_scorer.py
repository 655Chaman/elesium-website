#!/usr/bin/env python3
"""
rank_rent_niche_scorer.py - Digital Lead Asset (DLA) Kill Score, Title Cloud & EMD Anchor Auditor (v3.1)

Synthesizes practical local Rank & Rent / Pay-Per-Lead (PPL) selection & risk math:
  1. Kill Score (0-100) Evaluator:
       - Volume tier calibrated by market population (small 200-500, mid 500-800, metro 800-1200)
       - CPC profitability proxy ($10 maintenance, $30+ trades/roofing, $50+ legal/medical/insurance)
       - Advertiser competition floor (>= 0.05 confirms commercial urgency)
       - Page-1 "Chink in the Armor" replaceability (directory placeholders + unfocused local sites)
       - EMD availability bonus
  2. Keyword Golden / Intitle-to-Volume Ratio + Anti-"Near Me" Title Cloud Optimizer:
       - Strips weak noise tokens ("near me", "job", "jobs", "companies")
       - Ranks exact phrases by lowest `intitle_results / monthly_volume`
       - Builds a stacked semantic <title> leading with the lowest-ratio winner
  3. EMD Anchor-Text Penguin Safety Checker:
       - Checks planned/existing backlink anchors against disciplined 3-5 link EMD profiles
         (1 exact match, 2 LSI/cloud, 1 bare URL, 1 generic/junk) to prevent over-anchoring.

Usage:
  python3 engines/rank_rent_niche_scorer.py --candidates examples/sample_rank_rent_niches.json --out-dir dist/rr --json
  python3 engines/rank_rent_niche_scorer.py --check-anchors --domain phoenixpoolresurfacing.com --keyword "pool resurfacing phoenix" --anchors "pool resurfacing phoenix,pool resurfacing company phoenix,best pool resurfacing in phoenix,https://phoenixpoolresurfacing.com,click here" --json
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set

NOISE_PHRASES = ("near me", "jobs", "job", "salary", "salaries", "career", "careers", "diy", "how to", "free", "reddit", "youtube", "course", "training")
STOPWORDS: Set[str] = {"in", "the", "and", "of", "for", "a", "an", "to", "at", "by", "on", "with", "near", "me", "best", "top"}
DIRECTORY_DOMAINS: Set[str] = {
    "yelp.com", "angi.com", "angieslist.com", "bbb.org", "yellowpages.com",
    "thumbtack.com", "homeadvisor.com", "porch.com", "houzz.com", "mapquest.com",
    "expertise.com", "threebestrated.com", "facebook.com", "nextdoor.com",
}

PRESET_FILTERS: Dict[str, Dict[str, Any]] = {
    "operator_openings": {
        "label": "Operator Openings (solo budget, quick EMD wins)",
        "min_vol": 200, "max_vol": 1000, "min_cpc": 5.0, "max_cpc": 25.0, "min_comp": 0.05,
    },
    "team_targets": {
        "label": "Team Targets (real spend, strong intent, room for EMDs)",
        "min_vol": 300, "max_vol": 1200, "min_cpc": 15.0, "max_cpc": 45.0, "min_comp": 0.10,
    },
    "organization_opps": {
        "label": "Organization Opps (high-ticket commercial & contractors)",
        "min_vol": 140, "max_vol": 1200, "min_cpc": 30.0, "max_cpc": 85.0, "min_comp": 0.05,
    },
    "premium_professions": {
        "label": "Premium Professions (law, medical, restoration, finance)",
        "min_vol": 100, "max_vol": 2500, "min_cpc": 50.0, "max_cpc": 999.0, "min_comp": 0.05,
    },
}


def score_ppl_offer(offer: Dict[str, Any]) -> Dict[str, Any]:
    """Scores a Pay-Per-Lead network offer for town safety, ZIP coverage & payout leverage."""
    niche = str(offer.get("niche", "")).strip()
    city = str(offer.get("city", "")).strip()
    pop = int(offer.get("population", 0))
    payout = float(offer.get("payout_usd", 0.0))
    us_avg = float(offer.get("us_avg_payout_usd", max(1.0, payout)))
    cov_zips = int(offer.get("covered_zips", 0))
    tot_zips = max(1, int(offer.get("total_zips", 1)))
    payout_type = str(offer.get("payout_type", "per_call")).lower()
    comp_tier = str(offer.get("competition_tier", "M")).upper()
    live = bool(offer.get("offer_live", True))

    pct_vs_us = round(((payout - us_avg) / max(1.0, us_avg)) * 100.0, 1)
    zip_cov_ratio = round(cov_zips / tot_zips, 3)
    whole_city = cov_zips >= tot_zips

    sc = 0.0
    notes: List[str] = []
    if not live:
        notes.append("BLOCKER: offer_live is false — do NOT register a domain yet.")
    else:
        sc += 15
    if whole_city:
        sc += 25
        notes.append("Whole city covered (every ZIP monetizes).")
    elif zip_cov_ratio >= 0.7:
        sc += 15
        notes.append(f"Partial ZIP coverage ({cov_zips}/{tot_zips}). Confirm top buyer ZIPs.")
    else:
        notes.append(f"WARNING: Low ZIP coverage ({cov_zips}/{tot_zips}) — risk of unmonetized local calls.")
    if 20000 <= pop <= 60000:
        sc += 20
        notes.append("Small-town sweet spot (20K-60K population).")
    elif 10000 <= pop <= 150000:
        sc += 14
    elif pop > 0:
        sc += 8
    if pct_vs_us >= 50:
        sc += 25
    elif pct_vs_us >= 15:
        sc += 18
    elif pct_vs_us >= 0:
        sc += 12
    else:
        sc += 5
        notes.append(f"Pays below US baseline ({pct_vs_us:+.1f}%).")
    sc += {"E": 15, "M": 9, "H": 3}.get(comp_tier, 8)
    if not live:
        sc = min(sc, 20.0)

    tags: List[str] = []
    if whole_city and comp_tier == "E" and live:
        tags.append("safest_bets")
    if payout >= 250 or pct_vs_us >= 50:
        tags.append("top_payouts")
    if 20000 <= pop <= 60000:
        tags.append("small_towns")
    if sc >= 75:
        tags.append("recommended")

    return {
        "niche": niche,
        "city": city,
        "population": pop,
        "payout_type": payout_type,
        "payout_usd": payout,
        "pct_vs_us_avg": pct_vs_us,
        "covered_zips": f"{cov_zips}/{tot_zips}",
        "whole_city_covered": whole_city,
        "competition_tier": comp_tier,
        "ppl_score_100": int(round(max(0.0, min(100.0, sc)))),
        "verdict": "GREENLIGHT" if sc >= 75 else ("TEST_CAREFULLY" if sc >= 55 else "SKIP"),
        "quick_views": tags,
        "notes": notes,
    }


def compute_intitle_ratio(intitle_count: int, volume: int) -> float:
    return round(intitle_count / max(1, volume), 4)


def optimize_title_from_cloud(phrases: List[Dict[str, Any]], city: str = "", max_chars: int = 60) -> Dict[str, Any]:
    """Filters out 'near me'/noise, finds lowest intitle/volume winner, stacks unique cloud terms."""
    clean_phrases: List[Dict[str, Any]] = []
    rejected: List[str] = []
    token_freq: Counter = Counter()

    for p in phrases:
        kw = str(p.get("keyword", "")).strip().lower()
        vol = int(p.get("volume", 0))
        intitle = int(p.get("intitle", 0))
        if not kw:
            continue
        if any(bad in kw for bad in NOISE_PHRASES):
            rejected.append(kw)
            continue
        ratio = compute_intitle_ratio(intitle, vol)
        clean_phrases.append({"keyword": kw, "volume": vol, "intitle": intitle, "ratio": ratio})
        for tok in re.findall(r"[a-z0-9]+", kw):
            if tok not in STOPWORDS and len(tok) > 1:
                token_freq[tok] += 1

    if not clean_phrases:
        return {"primary_keyword": "", "recommended_title": "", "rejected_noise": rejected, "cloud_frequencies": {}}

    clean_phrases.sort(key=lambda x: (x["ratio"], -x["volume"]))
    winner = clean_phrases[0]
    title_words: List[str] = [w.capitalize() for w in winner["keyword"].split()]
    used_lower: Set[str] = {w.lower() for w in title_words}

    # Stack remaining high-frequency semantic words (never repeating city or adding 'near me')
    city_tokens = set(re.findall(r"[a-z0-9]+", city.lower()))
    for tok, _cnt in token_freq.most_common():
        if tok in used_lower or tok in city_tokens:
            continue
        candidate = " ".join(title_words + [tok.capitalize()])
        if len(candidate) <= max_chars:
            title_words.append(tok.capitalize())
            used_lower.add(tok)

    rec_title = " ".join(title_words)
    return {
        "primary_keyword": winner["keyword"],
        "primary_intitle_ratio": winner["ratio"],
        "primary_volume": winner["volume"],
        "recommended_title": rec_title,
        "title_length": len(rec_title),
        "rejected_noise": rejected,
        "cloud_frequencies": dict(token_freq.most_common(15)),
        "ranked_phrases": clean_phrases,
    }


def score_niche_opportunity(item: Dict[str, Any]) -> Dict[str, Any]:
    kw = str(item.get("keyword", "")).strip()
    city = str(item.get("city", "")).strip()
    pop_tier = str(item.get("market_size", "mid")).lower()  # small | mid | metro
    vol = int(item.get("volume", 0))
    cpc = float(item.get("cpc_usd", 0.0))
    ad_comp = float(item.get("advertiser_competition", 0.0))
    intitle = int(item.get("intitle_results", 0))
    inurl = int(item.get("inurl_results", 0))
    emd_available = bool(item.get("emd_available", False))
    strategy = str(item.get("strategy", "DTB")).upper()
    ppl_payout = float(item.get("ppl_payout_per_call", 0.0))
    ppl_offer_live = bool(item.get("ppl_offer_live", False))
    serp = list(item.get("page1_results", []))

    score = 0.0
    notes: List[str] = []

    # 1. Volume band fit (0-18 pts)
    bands = {"small": (200, 500), "mid": (500, 800), "metro": (800, 1200)}
    lo, hi = bands.get(pop_tier, (500, 800))
    if lo <= vol <= hi:
        score += 18
    elif vol >= lo * 0.6 and vol <= hi * 1.6:
        score += 13
    elif 140 <= vol < lo * 0.6 and cpc >= 25:
        score += 12
        notes.append("Low-volume high-ticket exception: 140-480/mo works when commercial jobs close at $5k-$50k+ (1-2 deals/mo justify lease).")
    elif vol >= 100:
        score += 7
    else:
        notes.append("Very low search volume (<100/mo); validate real call demand first.")

    # 2. CPC profitability proxy (0-20 pts)
    if cpc >= 50:
        score += 20
        notes.append("High-ticket vertical signal ($50+ CPC: legal/medical/insurance tier).")
    elif cpc >= 30:
        score += 17
        notes.append("Strong contractor/emergency ticket signal ($30+ CPC).")
    elif cpc >= 15:
        score += 12
    elif cpc >= 8:
        score += 7
    else:
        notes.append("Low CPC (<$8): margins may be too thin to support monthly rent.")

    # 3. Advertiser competition urgency (0-12 pts)
    if ad_comp >= 0.25:
        score += 12
    elif ad_comp >= 0.05:
        score += 9
    else:
        notes.append("Red flag: advertiser competition < 0.05 suggests weak commercial urgency.")

    # 4. Intitle (+ optional inurl) / volume ratio (0-15 pts)
    ratio = compute_intitle_ratio(intitle, vol)
    inurl_ratio = compute_intitle_ratio(inurl, vol) if inurl > 0 else None
    eff_ratio = round(0.65 * ratio + 0.35 * inurl_ratio, 4) if inurl_ratio is not None else ratio
    if eff_ratio <= 0.15:
        score += 15
    elif eff_ratio <= 0.35:
        score += 11
    elif eff_ratio <= 0.65:
        score += 6
    else:
        notes.append(f"Crowded intitle/inurl competition (ratio {eff_ratio}).")

    # 5. Page-1 "Chink in the Armor" replaceability (0-25 pts)
    dir_weak = 0
    local_weak = 0
    kw_lower = kw.lower()
    for r in serp[:10]:
        dom = str(r.get("domain", "")).lower().replace("www.", "")
        title = str(r.get("title", "")).lower()
        da = int(r.get("da", 50))
        page_links = int(r.get("page_links", 10))
        exact_in_title = kw_lower in title if kw_lower else False
        if dom in DIRECTORY_DOMAINS and (not exact_in_title or page_links <= 5):
            dir_weak += 1
        elif (not exact_in_title) and (da <= 40 or page_links <= 8):
            local_weak += 1
    replaceable = dir_weak + local_weak
    serp_pts = min(25, replaceable * 4.5)
    score += serp_pts
    if replaceable >= 4:
        notes.append(f"Strong page-1 opening: {replaceable} replaceable slots ({dir_weak} directory placeholders, {local_weak} unfocused locals).")
    elif serp:
        notes.append(f"Only {replaceable} clearly replaceable page-1 slots; check manually before committing.")

    # 6. EMD availability & PPL pre-verification (0-10 pts)
    if emd_available:
        score += 10
    else:
        notes.append("EMD unavailable: consider partial-match or clean aged/auction domain.")

    if strategy == "PPL" and not ppl_offer_live:
        score = max(0.0, score - 20.0)
        notes.append("BLOCKER (PPL): Do NOT build a PPL site before verifying an active network offer in this niche + city.")

    # Paid-Ads Equivalent Reality Check (anchor for DTB monthly lease pricing)
    assumed_cvr = max(0.01, float(item.get("assumed_cvr", 0.20)))
    assumed_close_rate = max(0.01, float(item.get("assumed_close_rate", 0.25)))
    est_paid_cpl = round(cpc / assumed_cvr, 2) if cpc > 0 else 0.0
    est_paid_cac = round(est_paid_cpl / assumed_close_rate, 2) if est_paid_cpl > 0 else 0.0
    if est_paid_cac >= 500:
        notes.append(
            f"Paid-Ads Anchor: at ${cpc:.2f} CPC ({int(assumed_cvr*100)}% CVR, {int(assumed_close_rate*100)}% close), "
            f"Google Ads costs ~${est_paid_cpl:,.0f}/lead and ~${est_paid_cac:,.0f}/booked job — strong lease value anchor."
        )

    final_score = int(round(max(0.0, min(100.0, score))))
    verdict = "BUILD_NOW" if final_score >= 75 else ("STRONG_CANDIDATE" if final_score >= 60 else ("NEEDS_REVIEW" if final_score >= 45 else "SKIP"))
    est_domain = re.sub(r"[^a-z0-9]", "", kw.lower()) + ".com" if kw else ""

    return {
        "keyword": kw,
        "city": city,
        "strategy": strategy,
        "kill_score_100": final_score,
        "verdict": verdict,
        "intitle_volume_ratio": ratio,
        "inurl_volume_ratio": inurl_ratio,
        "effective_ratio": eff_ratio,
        "cpc_usd": cpc,
        "est_paid_cpl_usd": est_paid_cpl,
        "est_paid_cac_usd": est_paid_cac,
        "replaceable_page1_slots": replaceable,
        "directory_placeholders": dir_weak,
        "unfocused_local_sites": local_weak,
        "emd_candidate": est_domain,
        "emd_available": emd_available,
        "ppl_payout_per_call": ppl_payout,
        "notes": notes,
    }


def audit_emd_anchors(domain: str, keyword: str, anchors: List[str], is_emd: bool = True) -> Dict[str, Any]:
    clean_dom = domain.lower().replace("https://", "").replace("http://", "").replace("www.", "").strip("/")
    kw_norm = keyword.strip().lower()
    generic_tokens = {"click here", "website", "visit site", "here", "learn more", "source", "link", "read more", "this site"}

    counts = {"exact_match": 0, "lsi_partial": 0, "bare_url": 0, "generic_junk": 0}
    kw_words = {w for w in re.findall(r"[a-z0-9]+", kw_norm) if w not in STOPWORDS}
    for a in anchors:
        al = a.strip().lower()
        if not al:
            continue
        if clean_dom.split(".")[0] in al or al.startswith(("http://", "https://", "www.")):
            counts["bare_url"] += 1
        elif al == kw_norm:
            counts["exact_match"] += 1
        elif al in generic_tokens:
            counts["generic_junk"] += 1
        elif kw_words and any(w in al for w in kw_words):
            counts["lsi_partial"] += 1
        else:
            counts["generic_junk"] += 1

    total = max(1, sum(counts.values()))
    exact_pct = round(counts["exact_match"] / total * 100.0, 1)
    warnings: List[str] = []
    if is_emd and counts["exact_match"] > max(1, total * 0.25):
        warnings.append(
            f"OVER-ANCHOR RISK (EMD): {counts['exact_match']}/{total} ({exact_pct}%) exact-match anchors! "
            "EMDs already carry the keyword in domain/URL/citations — target ~1 exact, 2 LSI/cloud, 1 bare URL, 1 generic per 5 links."
        )
    if counts["exact_match"] > 0 and counts["bare_url"] + counts["generic_junk"] == 0 and total >= 3:
        warnings.append("Missing bare URL / generic anchors to keep external link profile natural.")

    return {
        "domain": clean_dom,
        "keyword": kw_norm,
        "is_emd": is_emd,
        "total_links": sum(counts.values()),
        "anchor_counts": counts,
        "exact_match_pct": exact_pct,
        "recommended_5link_mix": {"exact_match": 1, "lsi_partial": 2, "bare_url": 1, "generic_junk": 1},
        "status": "SAFE" if not warnings else "OVER_ANCHOR_RISK",
        "warnings": warnings,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Rank & Rent DLA Kill Score, Title Cloud & EMD Anchor Auditor")
    parser.add_argument("--candidates", type=Path, default=None, help="JSON file with niche candidates and optional title_cloud_phrases")
    parser.add_argument("--ppl-offers", type=Path, default=None, help="JSON file listing PPL network offers (population, covered_zips, payout_usd, us_avg_payout_usd, competition_tier)")
    parser.add_argument("--preset", choices=sorted(PRESET_FILTERS.keys()), default=None, help="Optional discovery filter preset")
    parser.add_argument("--out-dir", type=Path, default=None)
    parser.add_argument("--check-anchors", action="store_true")
    parser.add_argument("--domain", default="")
    parser.add_argument("--keyword", default="")
    parser.add_argument("--anchors", default="", help="Comma-separated anchor texts")
    parser.add_argument("--not-emd", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    result: Dict[str, Any] = {}
    if args.check_anchors:
        anchor_list = [x.strip() for x in args.anchors.split(",") if x.strip()]
        result["anchor_audit"] = audit_emd_anchors(args.domain, args.keyword, anchor_list, is_emd=not args.not_emd)

    if args.preset:
        result["preset_applied"] = {"id": args.preset, **PRESET_FILTERS[args.preset]}

    if args.ppl_offers:
        raw_offers = json.loads(args.ppl_offers.read_text(encoding="utf-8"))
        offer_list = raw_offers.get("offers", raw_offers) if isinstance(raw_offers, dict) else raw_offers
        scored_offers = [score_ppl_offer(o) for o in offer_list]
        scored_offers.sort(key=lambda x: x["ppl_score_100"], reverse=True)
        result["ppl_offers"] = scored_offers
        if args.out_dir:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            omd = [
                "# Pay-Per-Lead (PPL) Offer Coverage & Payout Audit",
                "",
                "| Niche | City | Pop | Payout | vs US | ZIPs | Whole City | Comp | Score | Verdict |",
                "|---|---|---:|---:|---:|---|---|---|---:|---|",
                *[
                    f"| {o['niche']} | {o['city']} | {o['population']:,} | ${o['payout_usd']:,.2f} | {o['pct_vs_us_avg']:+.1f}% | `{o['covered_zips']}` | {'YES' if o['whole_city_covered'] else 'NO'} | `{o['competition_tier']}` | **{o['ppl_score_100']}/100** | `{o['verdict']}` |"
                    for o in scored_offers
                ],
            ]
            (args.out_dir / "ppl_offer_scores.md").write_text("\n".join(omd) + "\n", encoding="utf-8")

    if args.candidates:
        payload = json.loads(args.candidates.read_text(encoding="utf-8"))
        items = payload.get("candidates", payload if isinstance(payload, list) else [])
        if args.preset:
            pf = PRESET_FILTERS[args.preset]
            matched_items = [
                it for it in items
                if pf["min_vol"] <= int(it.get("volume", 0)) <= pf["max_vol"]
                and pf["min_cpc"] <= float(it.get("cpc_usd", 0.0)) <= pf["max_cpc"]
                and float(it.get("advertiser_competition", 0.0)) >= pf["min_comp"]
            ]
            result["preset_matched_count"] = len(matched_items)
            items_to_score = matched_items if matched_items else items
        else:
            items_to_score = items
        scored = [score_niche_opportunity(it) for it in items_to_score]
        scored.sort(key=lambda x: x["kill_score_100"], reverse=True)
        result["scored_candidates"] = scored
        if isinstance(payload, dict) and payload.get("title_cloud_phrases"):
            result["title_cloud"] = optimize_title_from_cloud(payload["title_cloud_phrases"], city=payload.get("city", ""))

        if args.out_dir:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            (args.out_dir / "rank_rent_scores.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            md = [
                "# Rank & Rent Digital Lead Asset Opportunity Report",
                "",
                "| Keyword | City | Path | Kill Score | Verdict | Ratio | Est. Paid CAC | Replaceable P1 | EMD |",
                "|---|---|---|---:|---|---:|---:|---:|---|",
                *[
                    f"| {s['keyword']} | {s['city']} | `{s['strategy']}` | **{s['kill_score_100']}/100** | `{s['verdict']}` | {s['intitle_volume_ratio']} | ${s['est_paid_cac_usd']:,.0f} | {s['replaceable_page1_slots']} | `{s['emd_candidate']}` |"
                    for s in scored
                ],
            ]
            if "title_cloud" in result:
                tc = result["title_cloud"]
                md.extend(["", "## Anti-'Near Me' Keyword-Cloud Title Winner", f"- **Winner:** `{tc['primary_keyword']}` (ratio `{tc['primary_intitle_ratio']}`)", f"- **Recommended `<title>`:** `{tc['recommended_title']}` ({tc['title_length']} chars)", f"- **Rejected Noise:** {', '.join(tc['rejected_noise']) or 'none'}"])
            (args.out_dir / "rank_rent_scores.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    if not result:
        parser.error("Supply --candidates <json> and/or --check-anchors.")

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for s in result.get("scored_candidates", []):
            print(f"[KILL SCORE {s['kill_score_100']:>3}/100] {s['verdict']:<16} {s['keyword']} ({s['city']}) ratio={s['intitle_volume_ratio']} replaceable={s['replaceable_page1_slots']}")
        if "anchor_audit" in result:
            aa = result["anchor_audit"]
            print(f"[EMD ANCHOR] {aa['status']} | exact={aa['exact_match_pct']}% | {aa['anchor_counts']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
