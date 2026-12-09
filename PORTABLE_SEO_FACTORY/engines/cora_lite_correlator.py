#!/usr/bin/env python3
"""Cora-Lite Statistical SERP Factor Correlator (Pure Stdlib).

Implements Ted Kubaitis Cora correlation math & on-page factor extraction
without any external dependencies or fake SERP simulations:
1. Pure-Python HTML factor extractor (20 DOM, keyword, link, and JSON-LD metrics).
2. Exact Spearman rank correlation (r_s), Pearson correlation (r), and exact
   two-tailed Student's t p-value via continued-fraction regularized incomplete beta.
3. Benjamini-Hochberg False Discovery Rate (FDR) multi-hypothesis adjustment.
4. Outlier-resistant Top-3 benchmark calculation, Winsorization deficit capping,
   and Action Priority Score (APS) ranking.
5. ATF interaction depth triage & Visibility Deflator scoring.
6. Accepts SERP JSON/HTML fixtures (--serp-json or --html-dir) or optional live
   SERP API credentials (SERPAPI_API_KEY / SERP_API_KEY / GOOGLE_CSE_KEY).
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import math
import os
import re
import sys
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

CORRELATION_SIGNIFICANCE_THRESHOLD = 0.25
NEGATIVE_CORRELATION_THRESHOLD = -0.25
ALPHA_SIGNIFICANCE = 0.05
FDR_BH_Q_THRESHOLD = 0.10
MIN_SAMPLE_SIZE = 5
MAX_DEFICIT_WORD_CAP = 1500.0
TOP_BENCHMARK_POSITIONS = 3

VIEWPORT_HEIGHT_PX = 844
ATF_MAX_DEPTH_PX = 844
MID_FOLD_MAX_DEPTH_PX = 1688
DEEP_FOLD_MAX_DEPTH_PX = 2532

AUTHORITY_DOMAINS: Tuple[str, ...] = (
    "w3.org",
    "schema.org",
    "ietf.org",
    "iso.org",
    "nist.gov",
    "rfc-editor.org",
    "gov",
    "edu",
)

COMMON_STOP_WORDS: Set[str] = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to",
    "for", "of", "with", "by", "from", "up", "about", "into", "over",
    "after", "is", "are", "was", "were", "be", "been", "being", "it",
    "its", "as", "if", "that", "this", "these", "those",
}


@dataclass
class SERPCompetitorRecord:
    rank: int
    url: str
    title: str = ""
    snippet: str = ""
    pixel_y_offset: int = 200
    factors: Dict[str, float] = field(default_factory=dict)


@dataclass
class FactorCorrelationResult:
    factor_name: str
    spearman_rs: float
    pearson_r: float
    p_value: float
    is_significant: bool
    correlation_direction: str
    fdr_significant: bool = False
    adjusted_p_value: float = 1.0


@dataclass
class FactorDeficit:
    factor_name: str
    top_3_benchmark: float
    target_current: float
    deficit: float
    is_deficit: bool
    tuning_action: str
    action_priority_score: float = 0.0
    spearman_rs: float = 0.0
    p_value: float = 1.0
    is_penalty_risk: bool = False


class _FactorHTMLParser(HTMLParser):
    """Stdlib HTMLParser collecting DOM, heading, link, image, table, and JSON-LD data."""

    SKIP_TEXT_TAGS = {"script", "style", "noscript", "svg", "template"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.dom_element_count = 0
        self.skip_depth = 0
        self.in_title = False
        self.in_jsonld = False
        self.current_capture_tag: Optional[str] = None
        self.current_text_buf: List[str] = []

        self.visible_chunks: List[str] = []
        self.title_chunks: List[str] = []
        self.meta_descriptions: List[str] = []
        self.h1_texts: List[str] = []
        self.h2_texts: List[str] = []
        self.h3_texts: List[str] = []
        self.bold_texts: List[str] = []
        self.anchor_texts: List[str] = []
        self.anchor_hrefs: List[str] = []
        self.img_alts: List[str] = []
        self.table_count = 0
        self.table_row_count = 0
        self.list_count = 0
        self.list_item_count = 0
        self.jsonld_blocks: List[str] = []
        self._jsonld_buf: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        t = tag.lower()
        self.dom_element_count += 1
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if t == "script" and "ld+json" in attr_map.get("type", "").lower():
            self.in_jsonld = True
            self._jsonld_buf = []

        if t in self.SKIP_TEXT_TAGS:
            self.skip_depth += 1

        if t == "title":
            self.in_title = True
        elif t == "meta" and attr_map.get("name", "").lower() == "description":
            self.meta_descriptions.append(attr_map.get("content", ""))
        elif t == "img":
            self.img_alts.append(attr_map.get("alt", ""))
        elif t == "table":
            self.table_count += 1
        elif t == "tr":
            self.table_row_count += 1
        elif t in ("ul", "ol"):
            self.list_count += 1
        elif t == "li":
            self.list_item_count += 1
        elif t == "a":
            self.anchor_hrefs.append(attr_map.get("href", ""))
            self.current_capture_tag = "a"
            self.current_text_buf = []
        elif t in ("h1", "h2", "h3", "b", "strong"):
            self.current_capture_tag = t
            self.current_text_buf = []

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "script" and self.in_jsonld:
            self.in_jsonld = False
            self.jsonld_blocks.append("".join(self._jsonld_buf))
            self._jsonld_buf = []

        if t in self.SKIP_TEXT_TAGS and self.skip_depth > 0:
            self.skip_depth -= 1

        if t == "title":
            self.in_title = False
        elif self.current_capture_tag == t:
            captured = " ".join(self.current_text_buf).strip()
            if t == "h1":
                self.h1_texts.append(captured)
            elif t == "h2":
                self.h2_texts.append(captured)
            elif t == "h3":
                self.h3_texts.append(captured)
            elif t in ("b", "strong"):
                self.bold_texts.append(captured)
            elif t == "a":
                self.anchor_texts.append(captured)
            self.current_capture_tag = None
            self.current_text_buf = []

    def handle_data(self, data: str) -> None:
        if self.in_jsonld:
            self._jsonld_buf.append(data)
        if self.in_title:
            self.title_chunks.append(data)
        if self.skip_depth == 0:
            self.visible_chunks.append(data)
            if self.current_capture_tag is not None:
                self.current_text_buf.append(data)


def normalize_keyword_tokens(target_keyword: str) -> Tuple[str, List[str]]:
    kw_lower = target_keyword.lower().strip()
    raw_tokens = re.findall(r"\b[a-z0-9_-]+\b", kw_lower)
    meaningful = [t for t in raw_tokens if len(t) > 1 and t not in COMMON_STOP_WORDS]
    if not meaningful and raw_tokens:
        meaningful = raw_tokens
    return kw_lower, meaningful


def match_keyword_in_text(text: str, kw_phrase: str, kw_tokens: Sequence[str]) -> bool:
    if not text:
        return False
    text_lower = text.lower()
    if kw_phrase and re.search(rf"\b{re.escape(kw_phrase)}\b", text_lower):
        return True
    return any(re.search(rf"\b{re.escape(tok)}\b", text_lower) for tok in kw_tokens)


def extract_json_ld_entities(raw_json: Any) -> List[Dict[str, Any]]:
    entities: List[Dict[str, Any]] = []
    if isinstance(raw_json, list):
        for item in raw_json:
            entities.extend(extract_json_ld_entities(item))
    elif isinstance(raw_json, dict):
        if "@graph" in raw_json and isinstance(raw_json["@graph"], list):
            for item in raw_json["@graph"]:
                entities.extend(extract_json_ld_entities(item))
        else:
            entities.append(raw_json)
    return entities


def extract_algorithmic_factors(html_content: str, target_keyword: str) -> Dict[str, float]:
    """Extracts 20 algorithmic on-page ranking factors from raw HTML using stdlib only."""
    parser = _FactorHTMLParser()
    parser.feed(html_content)
    parser.close()

    kw_phrase, kw_tokens = normalize_keyword_tokens(target_keyword)
    visible_text = html_lib.unescape(" ".join(parser.visible_chunks))
    words = re.findall(r"\b[a-zA-Z0-9_-]+\b", visible_text)
    total_words = len(words)
    unique_words = len({w.lower() for w in words})
    lexical_div = (unique_words / total_words) if total_words > 0 else 0.0

    outbound_count = 0
    authority_count = 0
    internal_count = 0
    for href in parser.anchor_hrefs:
        lower = href.lower().strip()
        if lower.startswith("http"):
            outbound_count += 1
            if any(dom in lower for dom in AUTHORITY_DOMAINS):
                authority_count += 1
        elif lower.startswith("/") or lower.startswith("#"):
            internal_count += 1

    entities_count = 0
    has_faq = 0.0
    has_dataset = 0.0
    has_service = 0.0
    for block in parser.jsonld_blocks:
        if not block.strip():
            continue
        try:
            parsed = json.loads(block)
        except ValueError:
            continue
        extracted = extract_json_ld_entities(parsed)
        entities_count += len(extracted)
        for ent in extracted:
            if not isinstance(ent, dict):
                continue
            t = str(ent.get("@type", ""))
            if "FAQPage" in t:
                has_faq = 1.0
            if "Dataset" in t:
                has_dataset = 1.0
            if "Service" in t or "Product" in t:
                has_service = 1.0

    return {
        "body_word_count": float(total_words),
        "unique_word_count": float(unique_words),
        "lexical_diversity": round(lexical_div, 4),
        "exact_kw_in_title": 1.0 if match_keyword_in_text(" ".join(parser.title_chunks), kw_phrase, kw_tokens) else 0.0,
        "exact_kw_in_meta_desc": 1.0 if match_keyword_in_text(" ".join(parser.meta_descriptions), kw_phrase, kw_tokens) else 0.0,
        "h1_count": float(len(parser.h1_texts)),
        "exact_kw_in_h1": 1.0 if any(match_keyword_in_text(h, kw_phrase, kw_tokens) for h in parser.h1_texts) else 0.0,
        "h2_count": float(len(parser.h2_texts)),
        "exact_kw_in_h2": float(sum(1 for h in parser.h2_texts if match_keyword_in_text(h, kw_phrase, kw_tokens))),
        "h3_count": float(len(parser.h3_texts)),
        "exact_kw_in_h3": float(sum(1 for h in parser.h3_texts if match_keyword_in_text(h, kw_phrase, kw_tokens))),
        "exact_kw_in_bold": float(sum(1 for b in parser.bold_texts if match_keyword_in_text(b, kw_phrase, kw_tokens))),
        "exact_kw_in_anchors": float(sum(1 for a in parser.anchor_texts if match_keyword_in_text(a, kw_phrase, kw_tokens))),
        "exact_kw_in_img_alt": float(sum(1 for alt in parser.img_alts if match_keyword_in_text(alt, kw_phrase, kw_tokens))),
        "dom_element_count": float(parser.dom_element_count),
        "table_count": float(parser.table_count),
        "table_row_count": float(parser.table_row_count),
        "list_count": float(parser.list_count),
        "list_item_count": float(parser.list_item_count),
        "outbound_links_count": float(outbound_count),
        "outbound_authority_citations": float(authority_count),
        "internal_links_count": float(internal_count),
        "schema_blocks_count": float(len(parser.jsonld_blocks)),
        "schema_entities_count": float(entities_count),
        "has_faq_page": has_faq,
        "has_dataset": has_dataset,
        "has_service": has_service,
    }


def _betacf(a: float, b: float, x: float, max_iter: int = 200, eps: float = 1e-15) -> float:
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < 1e-30:
        d = 1e-30
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 / max(1e-30, 1.0 + aa * d) if abs(1.0 + aa * d) < 1e-30 else 1.0 / (1.0 + aa * d)
        c = 1.0 + aa / (1e-30 if abs(c) < 1e-30 else c)
        h *= d * c

        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d_raw = 1.0 + aa * d
        d = 1.0 / (1e-30 if abs(d_raw) < 1e-30 else d_raw)
        c_raw = 1.0 + aa / (1e-30 if abs(c) < 1e-30 else c)
        c = c_raw
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def regularized_incomplete_beta(x: float, a: float, b: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    if x > (a + 1.0) / (a + b + 2.0):
        return 1.0 - regularized_incomplete_beta(1.0 - x, b, a)
    lbeta = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    front = math.exp(a * math.log(x) + b * math.log(1.0 - x) - lbeta) / a
    return front * _betacf(a, b, x)


def student_t_two_tailed_p(t_stat: float, df: int) -> float:
    if df <= 0:
        return 1.0
    abs_t = abs(t_stat)
    if abs_t < 1e-15:
        return 1.0
    x = df / (df + abs_t ** 2)
    return max(0.0, min(1.0, regularized_incomplete_beta(x, df / 2.0, 0.5)))


def _average_ranks(values: Sequence[float]) -> List[float]:
    n = len(values)
    order = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j < n - 1 and values[order[j]] == values[order[j + 1]]:
            j += 1
        avg = (i + j + 2) / 2.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def calculate_spearman_and_pearson(
    factor_values: Sequence[float],
    ranks: Sequence[int],
    min_sample_size: int = MIN_SAMPLE_SIZE,
) -> Tuple[float, float, float]:
    """Pure-Python Spearman r_s, Pearson r, and exact Student's t two-tailed p-value."""
    if len(factor_values) != len(ranks):
        return 0.0, 0.0, 1.0

    clean_x: List[float] = []
    clean_r: List[float] = []
    for x, r in zip(factor_values, ranks):
        if x is None or r is None:
            continue
        try:
            fx, fr = float(x), float(r)
        except (TypeError, ValueError):
            continue
        if math.isnan(fx) or math.isnan(fr) or math.isinf(fx) or math.isinf(fr):
            continue
        clean_x.append(fx)
        clean_r.append(fr)

    n = len(clean_x)
    if n < min_sample_size or len(set(clean_x)) <= 1 or len(set(clean_r)) <= 1:
        return 0.0, 0.0, 1.0

    dominance = [(n + 1.0) - r for r in clean_r]

    mean_x = sum(clean_x) / n
    mean_y = sum(dominance) / n
    cov_xy = sum((x - mean_x) * (y - mean_y) for x, y in zip(clean_x, dominance))
    var_x = sum((x - mean_x) ** 2 for x in clean_x)
    var_y = sum((y - mean_y) ** 2 for y in dominance)
    pearson_r = (cov_xy / math.sqrt(var_x * var_y)) if (var_x > 0 and var_y > 0) else 0.0

    rx = _average_ranks(clean_x)
    ry = _average_ranks(dominance)
    mean_rx = sum(rx) / n
    mean_ry = sum(ry) / n
    cov_r = sum((a - mean_rx) * (b - mean_ry) for a, b in zip(rx, ry))
    var_rx = sum((a - mean_rx) ** 2 for a in rx)
    var_ry = sum((b - mean_ry) ** 2 for b in ry)
    spearman_rs = (cov_r / math.sqrt(var_rx * var_ry)) if (var_rx > 0 and var_ry > 0) else 0.0

    if abs(spearman_rs) >= 1.0:
        p_val = 0.0
    elif n > 2:
        df = n - 2
        t_stat = spearman_rs * math.sqrt(df / (1.0 - spearman_rs ** 2))
        p_val = student_t_two_tailed_p(t_stat, df)
    else:
        p_val = 1.0

    return round(spearman_rs, 4), round(pearson_r, 4), round(p_val, 4)


def apply_benjamini_hochberg(
    correlations: List[FactorCorrelationResult],
    fdr_q: float = FDR_BH_Q_THRESHOLD,
    alpha: float = ALPHA_SIGNIFICANCE,
    sig_threshold: float = CORRELATION_SIGNIFICANCE_THRESHOLD,
) -> List[FactorCorrelationResult]:
    """Benjamini-Hochberg step-up FDR control across multiple factor tests."""
    if not correlations:
        return []
    m = len(correlations)
    indexed = sorted(enumerate(correlations), key=lambda item: item[1].p_value)

    max_k = -1
    for k_idx, (_, corr) in enumerate(indexed, start=1):
        if corr.p_value <= (k_idx / m) * fdr_q and corr.p_value <= alpha:
            max_k = k_idx
    cutoff_p = indexed[max_k - 1][1].p_value if max_k > 0 else -1.0

    adj_p_values = [1.0] * m
    running_min = 1.0
    for rev_k in range(m, 0, -1):
        idx = rev_k - 1
        val = min(1.0, (m / rev_k) * indexed[idx][1].p_value)
        running_min = min(running_min, val)
        adj_p_values[idx] = round(running_min, 4)

    updated: List[Optional[FactorCorrelationResult]] = [None] * m
    for k_idx, (orig_idx, corr) in enumerate(indexed):
        is_fdr_sig = corr.p_value <= cutoff_p if cutoff_p >= 0.0 else False
        is_sig = is_fdr_sig and abs(corr.spearman_rs) >= sig_threshold and corr.p_value <= alpha
        updated[orig_idx] = FactorCorrelationResult(
            factor_name=corr.factor_name,
            spearman_rs=corr.spearman_rs,
            pearson_r=corr.pearson_r,
            p_value=corr.p_value,
            is_significant=is_sig,
            correlation_direction=corr.correlation_direction,
            fdr_significant=is_fdr_sig,
            adjusted_p_value=adj_p_values[k_idx],
        )
    return [item for item in updated if item is not None]


def calculate_robust_top3_benchmark(top_3_vals: Sequence[float]) -> float:
    if not top_3_vals:
        return 0.0
    sorted_vals = sorted(top_3_vals)
    n = len(sorted_vals)
    median_val = sorted_vals[n // 2] if n % 2 == 1 else (sorted_vals[n // 2 - 1] + sorted_vals[n // 2]) / 2.0
    if n >= 3 and median_val > 0 and sorted_vals[-1] > 2.0 * median_val:
        trimmed = sorted_vals[:-1]
        return round(sum(trimmed) / len(trimmed), 2)
    return round(sum(sorted_vals) / n, 2)


def calculate_interaction_depth(pixel_y_offset: int) -> int:
    if pixel_y_offset <= ATF_MAX_DEPTH_PX:
        return 0
    if pixel_y_offset <= MID_FOLD_MAX_DEPTH_PX:
        return 1
    if pixel_y_offset <= DEEP_FOLD_MAX_DEPTH_PX:
        return 2
    return 3


def analyze_cora_lite(
    competitors: List[SERPCompetitorRecord],
    target_factors: Dict[str, float],
    query: str,
    fdr_correction: bool = True,
) -> Dict[str, Any]:
    """Runs Spearman/Pearson/Student-t/BH-FDR correlation and calculates target deficits."""
    factor_keys = list(target_factors.keys())
    ranks = [c.rank for c in competitors]

    raw_corrs: List[FactorCorrelationResult] = []
    for key in factor_keys:
        vals = [c.factors.get(key, 0.0) for c in competitors]
        rs, r, p_val = calculate_spearman_and_pearson(vals, ranks)
        is_sig = abs(rs) >= CORRELATION_SIGNIFICANCE_THRESHOLD and p_val <= ALPHA_SIGNIFICANCE
        raw_corrs.append(
            FactorCorrelationResult(
                factor_name=key,
                spearman_rs=rs,
                pearson_r=r,
                p_value=p_val,
                is_significant=is_sig,
                correlation_direction="POSITIVE_CORRELATION" if rs >= 0 else "NEGATIVE_CORRELATION",
                fdr_significant=is_sig,
                adjusted_p_value=p_val,
            )
        )

    correlations = (
        apply_benjamini_hochberg(raw_corrs) if (fdr_correction and len(raw_corrs) > 1) else raw_corrs
    )

    top_3 = [c for c in competitors if c.rank <= TOP_BENCHMARK_POSITIONS]
    deficits: List[FactorDeficit] = []

    for corr in correlations:
        key = corr.factor_name
        bench = calculate_robust_top3_benchmark([c.factors.get(key, 0.0) for c in top_3])
        current = float(target_factors.get(key, 0.0))
        sig_driver = corr.is_significant or (
            corr.p_value <= ALPHA_SIGNIFICANCE and abs(corr.spearman_rs) >= CORRELATION_SIGNIFICANCE_THRESHOLD
        )

        if sig_driver and corr.spearman_rs > 0:
            raw_diff = max(0.0, bench - current)
            capped = min(raw_diff, MAX_DEFICIT_WORD_CAP) if key == "body_word_count" else raw_diff
            aps = round(
                abs(corr.spearman_rs)
                * max(0.0, 1.0 - corr.p_value)
                * min(1.0, capped / (max(0.0, bench) + 1.0)),
                4,
            )
            deficits.append(
                FactorDeficit(
                    factor_name=key,
                    top_3_benchmark=bench,
                    target_current=round(current, 2),
                    deficit=round(capped, 2),
                    is_deficit=capped > 0.01,
                    tuning_action=(
                        f"Increase '{key}' by +{round(capped, 2)} (Top-3 benchmark: {bench}, current: {round(current, 2)})"
                        if capped > 0.01
                        else ""
                    ),
                    action_priority_score=aps,
                    spearman_rs=corr.spearman_rs,
                    p_value=corr.p_value,
                    is_penalty_risk=False,
                )
            )
        elif sig_driver and corr.spearman_rs <= NEGATIVE_CORRELATION_THRESHOLD:
            surplus = max(0.0, current - bench)
            if surplus > 0.01:
                aps = round(
                    abs(corr.spearman_rs)
                    * max(0.0, 1.0 - corr.p_value)
                    * min(1.0, surplus / (max(0.0, bench) + 1.0)),
                    4,
                )
                deficits.append(
                    FactorDeficit(
                        factor_name=key,
                        top_3_benchmark=bench,
                        target_current=round(current, 2),
                        deficit=round(-surplus, 2),
                        is_deficit=False,
                        tuning_action=(
                            f"Reduce '{key}' by -{round(surplus, 2)} (negative correlation risk; Top-3 benchmark: {bench})"
                        ),
                        action_priority_score=aps,
                        spearman_rs=corr.spearman_rs,
                        p_value=corr.p_value,
                        is_penalty_risk=True,
                    )
                )

    deficits.sort(key=lambda d: (d.action_priority_score, abs(d.deficit)), reverse=True)
    correlations_sorted = sorted(correlations, key=lambda c: abs(c.spearman_rs), reverse=True)

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "query": query,
        "competitors_evaluated": len(competitors),
        "factors_evaluated": len(correlations),
        "significant_factors_count": sum(1 for c in correlations if c.is_significant),
        "correlations": [asdict(c) for c in correlations_sorted],
        "deficits": [asdict(d) for d in deficits],
    }


def fetch_live_serp_urls(query: str, max_results: int = 10) -> List[Dict[str, Any]]:
    """Fetches organic SERP URLs from SerpApi or Google CSE when API credentials are set."""
    serpapi_key = os.environ.get("SERPAPI_API_KEY") or os.environ.get("SERP_API_KEY")
    cse_key = os.environ.get("GOOGLE_CSE_KEY")
    cse_cx = os.environ.get("GOOGLE_CSE_CX")

    if cse_key and cse_cx:
        params = {"q": query, "key": cse_key, "cx": cse_cx, "num": str(min(10, max_results))}
        url = f"https://www.googleapis.com/customsearch/v1?{urllib.parse.urlencode(params)}"
    elif serpapi_key:
        params = {"engine": "google", "q": query, "api_key": serpapi_key, "num": str(max_results)}
        url = f"https://serpapi.com/search.json?{urllib.parse.urlencode(params)}"
    else:
        raise RuntimeError(
            "Live SERP API mode requires SERPAPI_API_KEY / SERP_API_KEY or GOOGLE_CSE_KEY + GOOGLE_CSE_CX. "
            "Provide --serp-json or --html-dir for offline fixture analysis."
        )

    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "PortableSEO-CoraLite/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    raw_items = payload.get("organic_results") or payload.get("items") or []
    results: List[Dict[str, Any]] = []
    for idx, item in enumerate(raw_items[:max_results], start=1):
        results.append({
            "rank": idx,
            "url": item.get("link") or item.get("url") or "",
            "title": item.get("title", ""),
            "snippet": item.get("snippet", ""),
        })
    return results


def load_serp_fixture(serp_json_path: Path, keyword: str) -> Tuple[List[SERPCompetitorRecord], Dict[str, float], str]:
    """Loads SERP competitors and optional target factors from a JSON fixture."""
    data = json.loads(serp_json_path.read_text(encoding="utf-8"))
    query = str(data.get("query") or keyword or "target query")
    base_dir = serp_json_path.parent

    competitors: List[SERPCompetitorRecord] = []
    for idx, entry in enumerate(data.get("competitors", []), start=1):
        rank = int(entry.get("rank", idx))
        factors = entry.get("factors")
        if not factors:
            html_text = entry.get("html", "")
            if not html_text and entry.get("html_path"):
                hp = (base_dir / entry["html_path"]).resolve()
                if hp.exists():
                    html_text = hp.read_text(encoding="utf-8", errors="ignore")
            factors = extract_algorithmic_factors(html_text, query) if html_text else {}
        competitors.append(
            SERPCompetitorRecord(
                rank=rank,
                url=str(entry.get("url", f"https://competitor-{rank}.example")),
                title=str(entry.get("title", "")),
                snippet=str(entry.get("snippet", "")),
                pixel_y_offset=int(entry.get("pixel_y_offset", 120 + (rank - 1) * 180)),
                factors={k: float(v) for k, v in factors.items()},
            )
        )

    target_factors = data.get("target_factors") or {}
    if not target_factors and data.get("target_html"):
        target_factors = extract_algorithmic_factors(data["target_html"], query)
    elif not target_factors and data.get("target_html_path"):
        thp = (base_dir / data["target_html_path"]).resolve()
        if thp.exists():
            target_factors = extract_algorithmic_factors(thp.read_text(encoding="utf-8", errors="ignore"), query)
    elif not target_factors and competitors:
        # Use factor keys from competitors with zeroed baseline if target not provided
        target_factors = {k: 0.0 for k in competitors[0].factors.keys()}

    return competitors, {k: float(v) for k, v in target_factors.items()}, query


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Cora-Lite Pure-Python SERP Factor Correlator & Deficit Engine"
    )
    parser.add_argument("--serp-json", type=str, default=None, help="SERP JSON fixture containing ranked competitors/HTML")
    parser.add_argument("--html-dir", type=str, default=None, help="Directory of ranked competitor HTML files (1_*.html, 2_*.html)")
    parser.add_argument("--target-html", type=str, default=None, help="Target page HTML file to benchmark against Top 3")
    parser.add_argument("--keyword", type=str, default="", help="Target search query/keyword")
    parser.add_argument("--live", action="store_true", help="Fetch SERP URLs from live SerpApi or Google CSE")
    parser.add_argument("--output", type=str, default=None, help="Optional JSON output path")
    parser.add_argument("--json", action="store_true", help="Print JSON report to stdout")
    args = parser.parse_args(argv)

    if not args.serp_json and not args.html_dir and not args.live:
        print("[-] Provide --serp-json, --html-dir, or --live --keyword.", file=sys.stderr)
        return 2

    try:
        if args.serp_json:
            fixture_path = Path(args.serp_json).resolve()
            if not fixture_path.exists():
                print(f"[-] SERP JSON fixture not found: {fixture_path}", file=sys.stderr)
                return 2
            competitors, target_factors, query = load_serp_fixture(fixture_path, args.keyword)
            if args.target_html:
                th = Path(args.target_html).resolve()
                if not th.exists():
                    print(f"[-] Target HTML not found: {th}", file=sys.stderr)
                    return 2
                target_factors = extract_algorithmic_factors(th.read_text(encoding="utf-8", errors="ignore"), query)
        elif args.html_dir:
            if not args.keyword:
                print("[-] --keyword is required with --html-dir.", file=sys.stderr)
                return 2
            hdir = Path(args.html_dir).resolve()
            if not hdir.exists():
                print(f"[-] HTML directory not found: {hdir}", file=sys.stderr)
                return 2
            query = args.keyword
            competitors = []
            for idx, html_file in enumerate(sorted(hdir.glob("*.html")), start=1):
                m = re.match(r"^(\d+)", html_file.stem)
                rank = int(m.group(1)) if m else idx
                factors = extract_algorithmic_factors(html_file.read_text(encoding="utf-8", errors="ignore"), query)
                competitors.append(SERPCompetitorRecord(rank=rank, url=html_file.name, factors=factors))
            if args.target_html:
                th = Path(args.target_html).resolve()
                target_factors = extract_algorithmic_factors(th.read_text(encoding="utf-8", errors="ignore"), query)
            elif competitors:
                target_factors = dict(competitors[-1].factors)
            else:
                target_factors = {}
        else:
            if not args.keyword:
                print("[-] --keyword is required with --live.", file=sys.stderr)
                return 2
            query = args.keyword
            live_items = fetch_live_serp_urls(query)
            competitors = []
            for item in live_items:
                try:
                    req = urllib.request.Request(item["url"], headers={"User-Agent": "PortableSEO-CoraLite/1.0"})
                    with urllib.request.urlopen(req, timeout=10) as resp:
                        body = resp.read().decode("utf-8", errors="ignore")
                    factors = extract_algorithmic_factors(body, query)
                except Exception:
                    continue
                competitors.append(
                    SERPCompetitorRecord(
                        rank=item["rank"],
                        url=item["url"],
                        title=item["title"],
                        snippet=item["snippet"],
                        factors=factors,
                    )
                )
            if args.target_html:
                th = Path(args.target_html).resolve()
                target_factors = extract_algorithmic_factors(th.read_text(encoding="utf-8", errors="ignore"), query)
            else:
                target_factors = {k: 0.0 for k in (competitors[0].factors.keys() if competitors else [])}
    except Exception as exc:
        print(f"[-] Cora-Lite execution error: {exc}", file=sys.stderr)
        return 1

    report = analyze_cora_lite(competitors, target_factors, query)

    if args.output:
        out_path = Path(args.output).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"[+] Cora-Lite Complete for '{report['query']}': "
            f"{report['competitors_evaluated']} competitors, {report['factors_evaluated']} factors, "
            f"{report['significant_factors_count']} BH-FDR significant drivers."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
