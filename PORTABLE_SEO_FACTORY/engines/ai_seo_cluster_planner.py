#!/usr/bin/env python3
"""
ai_seo_cluster_planner.py - AI SEO Competitor-to-Cluster-to-Site Planner (v3.2)

Automates local AI SEO clustering with natural English word order and trade-specific copy:
  1. Ingests competitor ranking keyword exports (CSV or JSON) with volume, CPC,
     intitle, inurl, kd, and competition fields.
  2. Filters ruthlessly for local commercial / geo-intent buyer terms while routing
     non-geo ("how to"), proximity noise ("near me"), career ("jobs"), and off-niche
     terms into an explicit `excluded_unassigned_tray`.
  3. Uses stem-aware niche matching ("plumber" / "plumbing") so head synonyms reinforce
     the Homepage instead of creating a cannibalizing subpage.
  4. Preserves NATURAL English word order for cluster slugs, nav labels, and H1s
     ("water-heater-repair" / "Water Heater Repair", NEVER "heater-water").
  5. Computes BOTH `intitle / volume` AND `inurl / volume` competition ratios plus
     unique-word counts per cluster to size content depth (kept strictly in JSON/MD specs,
     NEVER leaked onto live homeowner-facing HTML pages).
  6. Generates concrete, human-paced, trade-specific `answer_capsule`, `highlights`,
     `process_steps`, and buyer `faqs` (zero AI-slop, zero em-dashes, passing burstiness).
  7. Emits `site_plan.json` directly consumable by `engines/rank_rent_site_blueprint.py`.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

NOISE_PATTERNS = (
    "near me", "job", "jobs", "salary", "salaries", "career", "careers",
    "hiring", "how to", "diy", "free", "reddit", "youtube", "course",
    "training", "school", "degree", "pdf", "wikipedia", "meaning",
    "definition", "meme", "lyrics", "supply store", "wholesale",
)

STOPWORDS: Set[str] = {
    "in", "the", "and", "of", "for", "a", "an", "to", "at", "by", "on", "with",
    "near", "me", "best", "top", "my", "our", "your", "is", "are", "from", "local",
}

GENERIC_SERVICE_TOKENS: Set[str] = {
    "service", "services", "company", "companies", "contractor", "contractors",
    "expert", "experts", "pro", "pros", "specialist", "specialists", "agency",
    "firm", "business", "team", "help", "cost", "price", "pricing", "quote", "quotes",
}

STATE_ABBRS: Set[str] = {
    "al", "ak", "az", "ar", "ca", "co", "ct", "de", "fl", "ga", "hi", "id", "il",
    "in", "ia", "ks", "ky", "la", "me", "md", "ma", "mi", "mn", "ms", "mo", "mt",
    "ne", "nv", "nh", "nj", "nm", "ny", "nc", "nd", "oh", "ok", "or", "pa", "ri",
    "sc", "sd", "tn", "tx", "ut", "vt", "va", "wa", "wv", "wi", "wy",
}

# Trade-specific, concrete, homeowner-ready copy templates (zero SEO jargon, zero em-dashes)
TRADE_COPY: List[Tuple[Tuple[str, ...], Dict[str, Any]]] = [
    (
        ("tankless",),
        {
            "capsule": "{brand} installs, flushes, and repairs gas and electric tankless water heaters in {city}. We size every unit to your peak hot-water load so back-to-back showers never turn cold. Call {phone} to schedule an on-site check and get a written quote before work begins.",
            "highlights": [
                "BTU and flow-rate sizing matched to your household fixtures",
                "Annual descaling flushes to protect heat exchangers from hard-water buildup",
                "Venting, gas-line pressure checks, and code-compliant shutoff valves",
                "Error-code diagnostics for ignition, thermostat, and flow-sensor faults",
            ],
            "process": [
                ("Call & Symptoms", "Share the unit brand, fuel type, and error code over the phone at {phone}."),
                ("On-Site Check", "A tech tests gas pressure, venting, and scale buildup, then writes out options and pricing."),
                ("Service & Verify", "We flush, repair, or install the unit and verify steady hot-water temp at two fixtures."),
            ],
            "faqs": [
                ("How often should a tankless unit be flushed in {city}?", "Once a year in hard-water areas keeps mineral scale off the heat exchanger and stops sudden temperature drops. Homes without a softener sometimes need a flush every 8 to 10 months."),
                ("Can my current gas line run a tankless upgrade?", "Maybe. Tankless burners often need a 3/4-inch line or higher gas pressure than a standard tank, which takes ten minutes to measure on site."),
            ],
        },
    ),
    (
        ("water heater",),
        {
            "capsule": "No hot water? {brand} repairs and replaces gas, electric, and hybrid water heaters across {city}. We check thermostats, elements, valves, and tank integrity first, never pushing a full replacement when a part fixes it. Reach dispatch at {phone}.",
            "highlights": [
                "Element, thermostat, thermocouple, and gas control valve replacement",
                "Anode rod inspection and sediment flushing to extend tank life",
                "Full tank swaps with expansion tanks, drip pans, and haul-away",
                "Written repair-versus-replace pricing laid out before any wrench turns",
            ],
            "process": [
                ("Call & Quick Triage", "Tell us the tank age, gas or electric setup, and whether water is leaking onto the floor."),
                ("Diagnostic Visit", "We isolate the failing part or confirm tank corrosion and hand you a flat written quote."),
                ("Fix & Pressure Test", "We complete the repair or swap, verify burner safety, and test hot water at the tap."),
            ],
            "faqs": [
                ("When should a leaking tank be replaced instead of repaired?", "If water drips from the bottom seam of the steel tank itself, the glass lining has failed. Replacement is the only safe fix."),
                ("How long does a standard tank replacement take?", "Most straight swap-outs finish in 2 to 4 hours, including draining, code upgrades, and hauling away the old tank."),
            ],
        },
    ),
    (
        ("drain",),
        {
            "capsule": "{brand} clears stubborn kitchen, bathroom, floor, and mainline drains throughout {city}. Standing water backs up fast and chemical drain gels eat pipe seals, so we rely on mechanical cabling and hydro jetting instead. Call {phone} for dispatch.",
            "highlights": [
                "Kitchen grease, bathroom hair, and laundry lint blockage removal",
                "Motorized auger cabling through cleanouts to protect finished sinks",
                "High-pressure hydro jetting for recurring heavy scale and root buildup",
                "Post-clearing flow test to confirm lines drain smoothly before we leave",
            ],
            "process": [
                ("Locate the Backup", "Tell us at {phone} which fixtures drain slowly or gurgle when another faucet runs."),
                ("Clear the Line", "We pull the cleanout cap and match cable size or jet pressure to your pipe material."),
                ("Confirm Flow", "We run multiple fixtures together to verify the blockage is gone, then tidy the work area."),
            ],
            "faqs": [
                ("Why do store-bought drain liquids keep failing?", "Caustic gels sit inside the trap, soften only part of a clog, and generate heat that can warp PVC or weaken older cast iron joints."),
                ("What causes drains to back up again a few weeks later?", "Recurring backups usually point to a belly in the main line, grease coating the pipe walls, or tree roots inside an outdoor joint."),
            ],
        },
    ),
    (
        ("sewer", "camera"),
        {
            "capsule": "Fiber-optic sewer camera inspections in {city} show cracks, bellies, offsets, and tree roots on video before any digging starts. Guesswork wastes money. Call {brand} at {phone} to book a scope and get an above-ground locator mark.",
            "highlights": [
                "HD push-camera footage showing joints, roots, grease, and pipe material",
                "Surface RF locating to paint exact depth and problem spots above ground",
                "Recorded clip provided for home-buying due diligence or insurance review",
                "Side-by-side repair options covering spot repair, jetting, or relining",
            ],
            "process": [
                ("Cleanout Access", "We locate the main sewer cleanout and set up protective drop cloths."),
                ("Live Video Scope", "You can watch the screen as we check every foot out toward the city tap."),
                ("Depth Mark & Plan", "We mark any fault above ground and explain the simplest lasting fix in plain language."),
            ],
            "faqs": [
                ("Should I scope a sewer line before buying a home in {city}?", "Yes, especially on houses over 20 years old or lots with mature trees. One camera check can flag a five-figure clay or cast-iron break before closing."),
                ("Does a sewer camera inspection require digging?", "No. We enter through an existing cleanout port and feed a flexible cable through the pipe."),
            ],
        },
    ),
    (
        ("slab leak",),
        {
            "capsule": "Warm floor spots, unexplained water bills, or running meter dials signal trouble underneath concrete. {brand} pinpoints slab leaks across {city} using acoustic listening and thermal imaging so repairs touch only the smallest area needed. Call {phone}.",
            "highlights": [
                "Static pressure tests verifying whether hot or cold lines are losing water",
                "Acoustic and thermal pinpoint detection before breaking a single tile",
                "Direct access repair, tunnel option, or overhead reroute comparison",
                "Photo documentation ready for homeowners insurance adjuster packets",
            ],
            "process": [
                ("Meter & Pressure Check", "We isolate fixtures to confirm active under-slab water loss right away."),
                ("Non-Invasive Pinpoint", "Acoustic sensors and thermal scans map the leak location with minimal guesswork."),
                ("Targeted Repair Quote", "You choose between spot repair or rerouting after seeing upfront written numbers."),
            ],
            "faqs": [
                ("How do I confirm a slab leak before calling?", "Shut off every faucet and appliance, then watch the small red triangle or dial on your water meter. If it keeps turning, water is escaping somewhere past the valve."),
                ("Is rerouting better than breaking concrete?", "Often yes on aging copper manifolds, because a single spot repair leaves older pipe right beside it still under pressure."),
            ],
        },
    ),
    (
        ("water damage", "restoration"),
        {
            "capsule": "Standing water spreads under baseboards within minutes. {brand} provides moisture mapping, extraction, and structural drying in {city}, documenting daily readings cleanly for property owners and insurers. Call {phone} right away to start drying.",
            "highlights": [
                "Rapid water extraction for burst pipes, appliance failures, and storms",
                "Pinless and invasive moisture meter tracking behind walls and subfloors",
                "Commercial dehumidifiers and air movers placed by psychrometric math",
                "Daily dry-out logs and photos organized for claims documentation",
            ],
            "process": [
                ("Stop the Source", "Shut the supply valve if safe and call {phone} to mobilize drying gear."),
                ("Extract & Map", "We pull standing water and map every wet cavity with thermal cameras."),
                ("Dry & Verify", "Equipment runs until wood and drywall hit safe baseline moisture readings."),
            ],
            "faqs": [
                ("How fast does mold risk rise after a leak?", "In warm indoor humidity, microbial growth can start within 24 to 48 hours on damp drywall or carpet backing."),
            ],
        },
    ),
    (
        ("fire damage", "smoke"),
        {
            "capsule": "{brand} handles fire damage stabilization, soot removal, and smoke odor treatment in {city}. Acidic soot keeps etching metal and grout until neutralized, so fast containment limits rebuild costs. Call {phone} for an on-site assessment.",
            "highlights": [
                "Emergency board-up and roof tarping to secure exposed framing",
                "Dry-sponge and chemical soot cleanup tailored by surface finish",
                "HEPA air scrubbing and odor neutralization beyond surface masking",
                "Itemized scope notes detailing salvageable vs. replace items",
            ],
            "process": [
                ("Secure the Property", "We evaluate structural access and stabilize openings right after clearance."),
                ("Contain & Clean", "Clean zones are sealed while crews remove charred debris and acidic soot."),
                ("Deodorize & Handover", "Air scrubbers clear smoke particles before final walkthrough verification."),
            ],
            "faqs": [
                ("Should I wipe soot off painted walls myself?", "No. Wet household cleaners smear oily soot deeper into pores and make professional removal much harder."),
            ],
        },
    ),
    (
        ("roof",),
        {
            "capsule": "{brand} inspects, repairs, and replaces residential and commercial roofs across {city}. We photograph flashing, valleys, hail bruising, and decking from the rooftop so you see real evidence before approving any scope. Call {phone}.",
            "highlights": [
                "Photo-backed leak tracing around pipe boots, chimneys, and valleys",
                "Shingle, metal, and flat-membrane repairs matched to local wind codes",
                "Decking moisture checks before nailing down replacement underlayment",
                "Written line-by-line scope with clear warranty terms",
            ],
            "process": [
                ("Exterior Inspection", "We walk the slope, check flashing details, and capture clear rooftop photos."),
                ("Review Options", "You get plain numbers comparing targeted repair vs. full replacement."),
                ("Install & Magnet Sweep", "Crews complete the work, clear debris, and sweep driveways for stray nails."),
            ],
            "faqs": [
                ("Can a leak show up feet away from the damaged shingle?", "Yes. Water travels along decking and rafters before dripping through drywall, which is why interior stains rarely sit directly below the entry point."),
            ],
        },
    ),
]


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-") or "service"


def _stem(tok: str) -> str:
    t = tok.lower()
    for suf in ("ers", "ing", "ion", "ies", "es", "er", "s"):
        if len(t) > len(suf) + 2 and t.endswith(suf):
            t = t[: -len(suf)]
            break
    return t


def _to_int(val: Any) -> int:
    try:
        return int(float(re.sub(r"[^0-9.-]", "", str(val)) or 0))
    except Exception:
        return 0


def _to_float(val: Any) -> float:
    try:
        return float(re.sub(r"[^0-9.-]", "", str(val)) or 0.0)
    except Exception:
        return 0.0


def load_keywords(path: Path) -> List[Dict[str, Any]]:
    if path.suffix.lower() == ".json":
        raw = json.loads(path.read_text(encoding="utf-8"))
        rows = raw.get("keywords", raw) if isinstance(raw, dict) else raw
        return [dict(r) for r in rows]
    rows_out: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            norm = {str(k).strip().lower(): str(v).strip() for k, v in r.items() if k}
            kw = norm.get("keyword") or norm.get("query") or norm.get("term") or ""
            if not kw:
                continue
            rows_out.append(
                {
                    "keyword": kw,
                    "volume": _to_int(norm.get("volume") or norm.get("vol") or norm.get("search volume")),
                    "cpc": _to_float(norm.get("cpc") or norm.get("cpc_usd") or norm.get("cpc ($)")),
                    "intitle": _to_int(norm.get("intitle") or norm.get("allintitle")),
                    "inurl": _to_int(norm.get("inurl") or norm.get("allinurl")),
                    "kd": _to_float(norm.get("kd") or norm.get("difficulty")),
                    "competition": _to_float(norm.get("competition") or norm.get("ad_comp") or "0.1"),
                }
            )
    return rows_out


def extract_city_tokens(city: str) -> Set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", city.lower()) if len(t) > 1}


def meaningful_tokens(phrase: str, city_tokens: Set[str]) -> List[str]:
    toks = re.findall(r"[a-z0-9]+", phrase.lower())
    return [t for t in toks if t not in STOPWORDS and t not in city_tokens and t not in STATE_ABBRS and len(t) > 1]


def compute_ratios(volume: int, intitle: int, inurl: int) -> Dict[str, float]:
    denom = max(1, volume)
    ti = round(intitle / denom, 4)
    iu = round(inurl / denom, 4)
    composite = round(0.65 * ti + 0.35 * iu, 4) if inurl > 0 else ti
    return {"intitle_ratio": ti, "inurl_ratio": iu, "composite_ratio": composite}


def recommend_nav_label(phrase: str, max_words: int = 3) -> str:
    # Preserve natural English word order; trim filler words gently
    words = [w for w in phrase.replace("-", " ").split() if w.lower() not in STOPWORDS]
    trimmed = [w.capitalize() for w in words[:max_words]]
    return " ".join(trimmed) or "Services"


def build_cloud_title(
    winner_kw: str,
    cluster_rows: List[Dict[str, Any]],
    city_tokens: Set[str],
    max_chars: int = 60,
) -> str:
    freq: Counter = Counter()
    for r in cluster_rows:
        for tok in re.findall(r"[a-z0-9]+", r["keyword"].lower()):
            if tok not in STOPWORDS and len(tok) > 1:
                freq[tok] += 1

    parts = [w.capitalize() for w in winner_kw.split()]
    used = {w.lower() for w in parts}
    used_stems = {_stem(w) for w in parts}
    extras: List[str] = []
    for tok, _cnt in freq.most_common():
        if tok in used or tok in city_tokens or tok in STATE_ABBRS or _stem(tok) in used_stems:
            continue
        sep = " | " if not extras else " & "
        cand = " ".join(parts) + sep + " ".join(extras + [tok.capitalize()])
        if len(cand) <= max_chars and len(extras) < 2:
            extras.append(tok.capitalize())
            used.add(tok)
            used_stems.add(_stem(tok))
    if extras:
        return (" ".join(parts) + " | " + " ".join(extras)).strip()[:max_chars].rstrip(" |&")
    return " ".join(parts)[:max_chars].strip()


def prescribe_word_depth(unique_word_count: int) -> Tuple[int, str]:
    if unique_word_count <= 5:
        return 450, "Tight micro-intent BOFU page (350-550 words, direct answer + process + FAQs)"
    if unique_word_count <= 10:
        return 700, "Focused service cluster (600-850 words, H2 sub-answers + trust block)"
    if unique_word_count <= 16:
        return 1000, "Rich topical cluster (850-1,200 words, FAQ capsules + process specs)"
    return 1400, "Deep pillar hub (1,200-1,600 words: consider splitting if 2+ distinct intents)"


def _match_trade_copy(phrase: str, niche: str, brand: str, city: str, phone: str, is_home: bool) -> Dict[str, Any]:
    hay = f"{phrase} {niche}".lower() if is_home else phrase.lower()
    if is_home and "plumb" in hay:
        return {
            "answer_capsule": (
                f"{brand} handles residential and commercial plumbing repairs across {city}, from hidden leaks "
                f"and clogged mainlines to failed water heaters. You get a real person on dispatch, upfront written "
                f"pricing before tools come out, and clean work areas afterward. Call {phone} to book a visit."
            ),
            "highlights": [
                "Same-day leak tracing, pipe repair, and fixture replacements",
                "Gas, electric, and tankless water heater troubleshooting and swaps",
                "Drain clearing, hydro jetting, and fiber-optic sewer camera checks",
                "Written quotes approved before any repair work starts",
            ],
            "process_steps": [
                {"title": "Call Dispatch", "detail": f"Share what stopped working or where water is leaking at {phone}."},
                {"title": "Diagnose & Quote", "detail": "A licensed tech inspects the issue and gives you clear written options."},
                {"title": "Repair & Verify", "detail": "We complete the fix, pressure-test the line, and clean up the site."},
            ],
            "faqs": [
                {"q": f"How fast can a plumber reach my property in {city}?", "a": "Urgent leaks and backed-up mainlines get priority same-day routing. Routine installs usually book within 24 to 48 hours."},
                {"q": "Do I see the price before repairs begin?", "a": "Yes. Once we inspect the line, we walk you through the exact repair scope and price before starting any billable work."},
            ],
        }
    for keys, tmpl in TRADE_COPY:
        if any(k in hay for k in keys):
            return {
                "answer_capsule": tmpl["capsule"].format(brand=brand, city=city, phone=phone),
                "highlights": [h.format(brand=brand, city=city, phone=phone) for h in tmpl["highlights"]],
                "process_steps": [
                    {"title": t, "detail": d.format(brand=brand, city=city, phone=phone)}
                    for t, d in tmpl["process"]
                ],
                "faqs": [
                    {"q": q.format(city=city, brand=brand), "a": a.format(city=city, brand=brand)}
                    for q, a in tmpl["faqs"]
                ],
            }
    # Specific, natural-cadence fallback (zero slop, zero em-dashes, no SEO jargon)
    label = phrase.strip().title()
    return {
        "answer_capsule": (
            f"Need dependable {phrase.lower()} in {city}? {brand} dispatches local technicians who inspect first, "
            f"explain what actually failed in plain English, and hand you a written quote before work begins. "
            f"Call {phone} directly to check same-day or next-day openings."
        ),
        "highlights": [
            f"Direct on-site evaluation for {phrase.lower()} across {city}",
            "Clear repair-versus-replace guidance backed by photos or test readings",
            "Upfront written pricing approved prior to starting work",
            "Functional testing and full cleanup before the tech leaves",
        ],
        "process_steps": [
            {"title": "Call & Scope", "detail": f"Describe your {phrase.lower()} issue and urgency at {phone}."},
            {"title": "Inspect & Price", "detail": "We measure the real problem on site and write out exact options."},
            {"title": "Complete & Check", "detail": "Work gets done cleanly, tested under real load, and walked through with you."},
        ],
        "faqs": [
            {"q": f"How is {label.lower()} priced in {city}?", "a": "Final cost depends on access, parts, and severity. You always get a firm written quote after diagnosis rather than a vague phone range."},
            {"q": "Will I be pushed into work I do not need?", "a": "No. When a targeted repair solves the issue safely, we recommend it before full replacement."},
        ],
    }


def plan_clusters(
    raw_rows: List[Dict[str, Any]],
    city: str,
    niche: str,
    primary_keyword: str,
    max_subpages: int = 6,
    require_geo: bool = True,
    brand_name: str = "Local Service Pros",
    domain_url: str = "https://example.com",
    tracking_phone: str = "+1-555-0100",
    contact_email: str = "",
    strategy: str = "DTB",
    attribution_mode: str = "standard_credit",
) -> Dict[str, Any]:
    city_name = city.split(",")[0].strip()
    city_tokens = extract_city_tokens(city)
    niche_stems = {_stem(t) for t in meaningful_tokens(niche, city_tokens)}
    primary_norm = primary_keyword.strip().lower()
    primary_core_stems = {_stem(t) for t in meaningful_tokens(primary_norm, city_tokens) if t not in GENERIC_SERVICE_TOKENS}
    home_stems = niche_stems | primary_core_stems

    seen: Set[str] = set()
    kept: List[Dict[str, Any]] = []
    excluded: List[Dict[str, Any]] = []

    for r in raw_rows:
        kw = re.sub(r"\s+", " ", str(r.get("keyword", "")).strip().lower())
        if not kw or kw in seen:
            continue
        seen.add(kw)
        vol = _to_int(r.get("volume", 0))
        cpc = _to_float(r.get("cpc", 0.0))
        intitle = _to_int(r.get("intitle", 0))
        inurl = _to_int(r.get("inurl", 0))
        kd = _to_float(r.get("kd", 0.0))
        comp = _to_float(r.get("competition", 0.0))

        reason = ""
        if any(p in kw for p in NOISE_PATTERNS):
            reason = "noise_or_non_buyer_intent"
        elif require_geo and city_tokens and not any(ct in kw for ct in city_tokens):
            reason = "missing_geo_intent"
        elif vol < 10 and kw != primary_norm:
            reason = "ultra_low_volume"

        if reason:
            excluded.append({"keyword": kw, "volume": vol, "cpc": cpc, "reason": reason})
            continue

        ratios = compute_ratios(vol, intitle, inurl)
        kept.append(
            {
                "keyword": kw,
                "volume": vol,
                "cpc": cpc,
                "intitle": intitle,
                "inurl": inurl,
                "kd": kd,
                "competition": comp,
                **ratios,
            }
        )

    # Group using NATURAL ENGLISH WORD ORDER + stem-aware homepage head matching
    groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for row in kept:
        kw = row["keyword"]
        ordered_toks = meaningful_tokens(kw, city_tokens)
        non_generic_ordered = [
            t for t in ordered_toks
            if t not in GENERIC_SERVICE_TOKENS and _stem(t) not in home_stems
        ]

        # Exact match OR head synonyms (e.g., "plumber austin" when niche is "plumbing") go to Homepage!
        if kw == primary_norm or not non_generic_ordered:
            groups["__home__"].append(row)
        else:
            # Keep natural English phrase order up to 3 meaningful tokens (never sorted!)
            phrase_key = " ".join(non_generic_ordered[:3])
            groups[phrase_key].append(row)

    if not groups["__home__"] and kept:
        best_home = sorted(kept, key=lambda x: (x["composite_ratio"], -x["volume"]))[0]
        for k, vals in list(groups.items()):
            if best_home in vals:
                vals.remove(best_home)
                if not vals:
                    del groups[k]
                break
        groups["__home__"].append(best_home)

    def finalize_cluster(phrase_key: str, rows: List[Dict[str, Any]], is_home: bool) -> Dict[str, Any]:
        rows_sorted = sorted(rows, key=lambda x: (x["composite_ratio"], -x["volume"]))
        winner = rows_sorted[0]
        if is_home and primary_norm:
            for r in rows_sorted:
                if r["keyword"] == primary_norm:
                    winner = r
                    break
        unique_words: Set[str] = set()
        for r in rows_sorted:
            for tok in re.findall(r"[a-z0-9]+", r["keyword"]):
                if tok not in STOPWORDS and len(tok) > 1:
                    unique_words.add(tok)
        rec_words, depth_note = prescribe_word_depth(len(unique_words))
        total_vol = sum(r["volume"] for r in rows_sorted)
        avg_cpc = round(
            sum(r["cpc"] for r in rows_sorted if r["cpc"] > 0) / max(1, sum(1 for r in rows_sorted if r["cpc"] > 0)),
            2,
        )

        meta_title = build_cloud_title(winner["keyword"], rows_sorted, city_tokens)
        if is_home:
            h1 = " ".join(w.capitalize() for w in winner["keyword"].split())
            slug = ""
            nav_label = "Home"
            display_phrase = niche
        else:
            nav_label = recommend_nav_label(phrase_key, max_words=3)
            h1 = f"{phrase_key.title()} in {city_name}"
            slug = slugify(phrase_key)
            display_phrase = phrase_key

        trade_copy = _match_trade_copy(display_phrase, niche, brand_name, city, tracking_phone, is_home=is_home)
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", trade_copy["answer_capsule"].strip()) if s.strip()]
        meta_desc = sents[0]
        if len(sents) > 1 and len(meta_desc) + 1 + len(sents[1]) <= 158:
            meta_desc = f"{meta_desc} {sents[1]}"
        if len(meta_desc) > 158:
            cut = meta_desc[:155].rsplit(",", 1)[0] if "," in meta_desc[:155] else meta_desc[:155].rsplit(" ", 1)[0]
            meta_desc = cut.rstrip(",;:") + "."

        return {
            "is_home": is_home,
            "slug": slug,
            "nav_label": nav_label,
            "url_path": "/" if is_home else f"/{slug}/",
            "primary_keyword": winner["keyword"],
            "display_phrase": display_phrase,
            "meta_title": meta_title,
            "h1": h1,
            "meta_description": meta_desc,
            "total_volume": total_vol,
            "avg_cpc_usd": avg_cpc,
            "best_intitle_ratio": winner["intitle_ratio"],
            "best_inurl_ratio": winner["inurl_ratio"],
            "unique_word_count": len(unique_words),
            "unique_words": sorted(unique_words),
            "recommended_word_count": rec_words,
            "depth_guidance": depth_note,
            "keyword_count": len(rows_sorted),
            "keywords": rows_sorted,
            "copy": trade_copy,
        }

    home_cluster = finalize_cluster("__home__", groups.pop("__home__", []), is_home=True)
    sub_items = sorted(groups.items(), key=lambda kv: (-sum(x["volume"] for x in kv[1]), -max((x["cpc"] for x in kv[1]), default=0)))

    sub_clusters: List[Dict[str, Any]] = []
    for key, vals in sub_items[:max_subpages]:
        sub_clusters.append(finalize_cluster(key, vals, is_home=False))
    for key, vals in sub_items[max_subpages:]:
        for v in vals:
            excluded.append({"keyword": v["keyword"], "volume": v["volume"], "cpc": v["cpc"], "reason": "exceeds_tight_microsite_cap"})

    # Cross-page cannibalization audit
    conflicts: List[str] = []
    seen_slugs: Set[str] = set()
    home_kw = home_cluster["primary_keyword"].lower()
    for sc in sub_clusters:
        if sc["slug"] in seen_slugs:
            conflicts.append(f"Duplicate slug '/{sc['slug']}/' detected.")
        seen_slugs.add(sc["slug"])
        if home_kw and home_kw in sc["h1"].lower():
            conflicts.append(f"Cannibalization risk: '/{sc['slug']}/' H1 contains homepage keyword '{home_kw}'.")
        if home_kw and home_kw in sc["meta_title"].lower():
            conflicts.append(f"Cannibalization risk: '/{sc['slug']}/' <title> repeats homepage exact keyword '{home_kw}'.")

    def _to_blueprint_page(cl: Dict[str, Any], is_home: bool) -> Dict[str, Any]:
        page_obj: Dict[str, Any] = {
            "meta_title": cl["meta_title"],
            "meta_description": cl["meta_description"],
            "h1": cl["h1"],
            "answer_capsule": cl["copy"]["answer_capsule"],
            "highlights": cl["copy"]["highlights"],
            "process_steps": cl["copy"]["process_steps"],
            "faqs": cl["copy"]["faqs"],
        }
        if not is_home:
            page_obj["slug"] = cl["slug"]
            page_obj["nav_label"] = cl["nav_label"]
        return page_obj

    site_plan: Dict[str, Any] = {
        "brand_name": brand_name,
        "domain_url": domain_url.rstrip("/"),
        "city": city,
        "niche": niche,
        "primary_keyword": home_cluster["primary_keyword"],
        "tracking_phone": tracking_phone,
        "contact_email": contact_email,
        "strategy": strategy.upper(),
        "attribution_mode": attribution_mode,
        "license_number": "",
        "license_registry_url": "",
        "maps_query": f"{city} {niche}",
        "home_page": _to_blueprint_page(home_cluster, is_home=True),
        "subpages": [_to_blueprint_page(sc, is_home=False) for sc in sub_clusters],
    }

    return {
        "city": city,
        "niche": niche,
        "strategy": strategy.upper(),
        "total_input_keywords": len(raw_rows),
        "kept_keywords": len(kept),
        "excluded_count": len(excluded),
        "planned_page_count": 1 + len(sub_clusters),
        "cannibalization_conflicts": conflicts,
        "home_cluster": {k: v for k, v in home_cluster.items() if k != "copy"},
        "subpage_clusters": [{k: v for k, v in sc.items() if k != "copy"} for sc in sub_clusters],
        "excluded_unassigned_tray": excluded,
        "site_plan": site_plan,
    }


def render_markdown(res: Dict[str, Any]) -> str:
    lines = [
        f"# AI SEO Cluster Plan: {res['niche'].title()} ({res['city']})",
        "",
        f"- **Strategy:** `{res['strategy']}` | **Kept Keywords:** `{res['kept_keywords']}` / `{res['total_input_keywords']}` | **Excluded Tray:** `{res['excluded_count']}`",
        f"- **Planned Pages:** `{res['planned_page_count']}` | **Cannibalization Conflicts:** `{len(res['cannibalization_conflicts'])}`",
        "",
        "| URL | Nav Label | Primary Keyword | Vol | Avg CPC | Intitle Ratio | Inurl Ratio | Unique Words | Target Depth |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for cl in [res["home_cluster"], *res["subpage_clusters"]]:
        lines.append(
            f"| `{cl['url_path']}` | {cl['nav_label']} | `{cl['primary_keyword']}` | {cl['total_volume']} | "
            f"${cl['avg_cpc_usd']:.2f} | {cl['best_intitle_ratio']} | {cl['best_inurl_ratio']} | "
            f"{cl['unique_word_count']} | {cl['recommended_word_count']}w |"
        )
    if res["cannibalization_conflicts"]:
        lines.extend(["", "## Cannibalization Warnings", *[f"- {c}" for c in res["cannibalization_conflicts"]]])
    if res["excluded_unassigned_tray"]:
        lines.extend(["", "## Excluded / Unassigned Tray", *[f"- `{e['keyword']}` (`{e['reason']}`)" for e in res["excluded_unassigned_tray"][:25]]])
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="AI SEO Competitor-to-Cluster-to-Site Planner")
    parser.add_argument("--input", type=Path, required=True, help="CSV or JSON keyword export")
    parser.add_argument("--city", required=True)
    parser.add_argument("--niche", required=True)
    parser.add_argument("--primary-keyword", default="")
    parser.add_argument("--brand", default="Local Service Experts")
    parser.add_argument("--domain", default="https://example.com")
    parser.add_argument("--phone", default="+1-555-0100")
    parser.add_argument("--email", default="")
    parser.add_argument("--strategy", default="DTB", choices=["DTB", "PPL", "dtb", "ppl"])
    parser.add_argument("--attribution-mode", default="standard_credit", choices=["standard_credit", "white_label"])
    parser.add_argument("--max-subpages", type=int, default=6)
    parser.add_argument("--allow-non-geo", action="store_true")
    parser.add_argument("--out-dir", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    rows = load_keywords(args.input)
    res = plan_clusters(
        rows,
        city=args.city,
        niche=args.niche,
        primary_keyword=args.primary_keyword,
        max_subpages=args.max_subpages,
        require_geo=not args.allow_non_geo,
        brand_name=args.brand,
        domain_url=args.domain,
        tracking_phone=args.phone,
        contact_email=args.email,
        strategy=args.strategy,
        attribution_mode=args.attribution_mode,
    )
    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "cluster_report.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
        (args.out_dir / "cluster_report.md").write_text(render_markdown(res), encoding="utf-8")
        (args.out_dir / "site_plan.json").write_text(json.dumps(res["site_plan"], indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(
            f"[CLUSTER PLANNER] {res['planned_page_count']} pages planned from {res['kept_keywords']}/{res['total_input_keywords']} keywords "
            f"(excluded={res['excluded_count']}, conflicts={len(res['cannibalization_conflicts'])})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
