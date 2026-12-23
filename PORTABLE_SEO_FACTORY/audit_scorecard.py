#!/usr/bin/env python3
"""
audit_scorecard.py — Deterministic 12-Dimension SEO & GEO Scorecard Auditor

Scans any target repository (HTML, Next.js, Vite/React, Astro, Vue, Svelte, Markdown)
using 100% Python standard library and outputs:
  1. Brutal 1-10 Scorecard across 12 SEO + GEO dimensions (never sugarcoated)
  2. Timeframe Reality Check calibrated against --expected-months and --da
  3. Split Remediation Plan: [AGENT-AUTONOMOUS] vs [OWNER / MANUAL]

Usage:
  python3 audit_scorecard.py --project-root . --domain https://example.com --expected-months 3 --da 5
  python3 audit_scorecard.py --project-root . --format json
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


SKIP_DIRS: Set[str] = {
    ".git",
    "node_modules",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".astro",
    "__pycache__",
    ".venv",
    "venv",
    ".pytest_cache",
    ".idea",
    ".vscode",
    "PORTABLE_SEO_FACTORY",
}

PAGE_EXTENSIONS: Set[str] = {
    ".html",
    ".htm",
    ".tsx",
    ".jsx",
    ".astro",
    ".vue",
    ".svelte",
    ".md",
    ".mdx",
}

HTML_EXTENSIONS: Set[str] = {".html", ".htm"}

AI_BOTS: Tuple[str, ...] = (
    "gptbot",
    "chatgpt-user",
    "oai-searchbot",
    "perplexitybot",
    "claudebot",
    "anthropic-ai",
    "google-extended",
    "applebot-extended",
    "bytespider",
)

# Exact 92-term Anti-Slop AI cliché dictionary
ANTI_SLOP_TERMS: Tuple[str, ...] = (
    "delve",
    "delve into",
    "delving into",
    "tapestry",
    "beacon",
    "beacon of innovation",
    "testament to",
    "game-changer",
    "game changing",
    "paradigm shift",
    "revolutionize",
    "revolutionizing",
    "seamless",
    "seamlessly",
    "seamless integration",
    "unlock the power",
    "harness the power",
    "cutting-edge",
    "state-of-the-art",
    "next-generation",
    "in today's fast-paced",
    "in today's digital landscape",
    "ever-evolving",
    "digital landscape",
    "robust",
    "leverage",
    "synergy",
    "holistic",
    "empower",
    "empowering",
    "elevate",
    "transformative",
    "groundbreaking",
    "unleash",
    "supercharge",
    "streamline",
    "comprehensive suite",
    "tailored solutions",
    "look no further",
    "at the forefront",
    "navigate the complexities",
    "demystify",
    "deep dive",
    "dive into",
    "embark on",
    "foster",
    "spearhead",
    "bolster",
    "augment",
    "best-in-class",
    "world-class",
    "industry-leading",
    "mission-critical",
    "end-to-end",
    "turnkey",
    "bespoke",
    "meticulous",
    "meticulously",
    "paramount",
    "pivotal",
    "crucial",
    "vital",
    "myriad",
    "plethora",
    "multifaceted",
    "nuanced",
    "realm",
    "poised to",
    "pave the way",
    "usher in",
    "reimagine",
    "redefine",
    "reshape",
    "disrupt",
    "disruptive",
    "scalable solutions",
    "actionable insights",
    "data-driven",
    "value proposition",
    "pain points",
    "moving forward",
    "in conclusion",
    "ultimately",
    "moreover",
    "furthermore",
    "additionally",
    "it's worth noting",
    "notably",
    "needless to say",
    "rest assured",
    "one-stop shop",
    "bridge the gap",
)

GENERIC_ANCHORS: Set[str] = {
    "click here",
    "read more",
    "learn more",
    "more",
    "here",
    "link",
    "this",
    "view more",
    "see more",
}


class LightweightHTMLInspector(HTMLParser):
    """Extracts structural SEO/CWV/GEO signals from HTML documents."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.in_h1 = False
        self.in_h2 = False
        self.in_a = False
        self.in_script = False
        self.in_style = False
        self.in_head = False
        self.script_type = ""
        self.current_a_href = ""
        self.current_a_text: List[str] = []
        self.current_h1_text: List[str] = []
        self.current_h2_text: List[str] = []
        self.current_script_buf: List[str] = []

        self.titles: List[str] = []
        self.h1s: List[str] = []
        self.h2s: List[str] = []
        self.meta_descriptions: List[str] = []
        self.meta_robots: List[str] = []
        self.canonicals: List[str] = []
        self.has_viewport = False
        self.has_gsc_verification = False
        self.json_ld_blocks: List[str] = []
        self.links: List[Tuple[str, str]] = []
        self.imgs: List[Dict[str, str]] = []
        self.head_blocking_scripts = 0
        self.head_deferred_scripts = 0
        self.has_answer_capsule = False
        self.visible_text_parts: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        tag_l = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        cls_val = attr_map.get("class", "").lower()
        id_val = attr_map.get("id", "").lower()
        if "answer-capsule" in cls_val or "answercapsule" in cls_val or "answer-capsule" in id_val:
            self.has_answer_capsule = True

        if tag_l == "head":
            self.in_head = True
        elif tag_l == "title":
            self.in_title = True
        elif tag_l == "h1":
            self.in_h1 = True
            self.current_h1_text = []
        elif tag_l == "h2":
            self.in_h2 = True
            self.current_h2_text = []
        elif tag_l == "a":
            self.in_a = True
            self.current_a_href = attr_map.get("href", "")
            self.current_a_text = []
        elif tag_l == "meta":
            name = attr_map.get("name", "").lower()
            content = attr_map.get("content", "")
            if name == "description":
                self.meta_descriptions.append(content)
            elif name == "robots":
                self.meta_robots.append(content.lower())
            elif name == "viewport":
                self.has_viewport = True
            elif name == "google-site-verification":
                self.has_gsc_verification = True
        elif tag_l == "link":
            rel = attr_map.get("rel", "").lower()
            href = attr_map.get("href", "")
            if "canonical" in rel.split():
                self.canonicals.append(href)
        elif tag_l == "img":
            self.imgs.append(
                {
                    "src": attr_map.get("src", ""),
                    "alt": attr_map.get("alt", ""),
                    "width": attr_map.get("width", ""),
                    "height": attr_map.get("height", ""),
                    "loading": attr_map.get("loading", ""),
                }
            )
        elif tag_l == "script":
            self.in_script = True
            self.script_type = attr_map.get("type", "").lower()
            self.current_script_buf = []
            if self.in_head and "ld+json" not in self.script_type:
                has_src = "src" in attr_map
                if has_src:
                    is_async = "async" in attr_map or "defer" in attr_map or self.script_type == "module"
                    if is_async:
                        self.head_deferred_scripts += 1
                    else:
                        self.head_blocking_scripts += 1
        elif tag_l == "style":
            self.in_style = True

    def handle_endtag(self, tag: str) -> None:
        tag_l = tag.lower()
        if tag_l == "head":
            self.in_head = False
        elif tag_l == "title":
            self.in_title = False
        elif tag_l == "h1":
            self.in_h1 = False
            text = " ".join(self.current_h1_text).strip()
            if text:
                self.h1s.append(text)
        elif tag_l == "h2":
            self.in_h2 = False
            text = " ".join(self.current_h2_text).strip()
            if text:
                self.h2s.append(text)
        elif tag_l == "a":
            self.in_a = False
            anchor = " ".join(self.current_a_text).strip()
            self.links.append((self.current_a_href, anchor))
        elif tag_l == "script":
            if "ld+json" in self.script_type:
                raw = "".join(self.current_script_buf).strip()
                if raw:
                    self.json_ld_blocks.append(raw)
            self.in_script = False
            self.script_type = ""
        elif tag_l == "style":
            self.in_style = False

    def handle_data(self, data: str) -> None:
        if self.in_script:
            self.current_script_buf.append(data)
            return
        if self.in_style:
            return
        if self.in_title:
            self.titles.append(data.strip())
        if self.in_h1:
            self.current_h1_text.append(data.strip())
        if self.in_h2:
            self.current_h2_text.append(data.strip())
        if self.in_a:
            self.current_a_text.append(data.strip())
        stripped = data.strip()
        if stripped:
            self.visible_text_parts.append(stripped)


@dataclass
class DimensionResult:
    id: int
    name: str
    score: int
    verdict: str
    evidence: List[str]
    gaps: List[str]


def verdict_for_score(score: int) -> str:
    if score >= 9:
        return "ELITE"
    if score >= 7:
        return "STRONG"
    if score >= 5:
        return "MEDIOCRE"
    if score >= 3:
        return "WEAK"
    return "CRITICAL"


def clamp_score(val: float) -> int:
    return max(1, min(10, int(round(val))))


def is_test_or_config_file(path: Path) -> bool:
    name = path.name.lower()
    if any(tok in name for tok in (".test.", ".spec.", ".stories.", "tsconfig", "eslint", "prettier")):
        return True
    return False


def walk_target_repo(root: Path) -> Dict[str, Any]:
    """Collects technical artifacts and page/source files across the repository."""
    html_files: List[Path] = []
    source_page_files: List[Path] = []
    robots_files: List[Path] = []
    sitemap_files: List[Path] = []
    llms_files: List[Path] = []
    llms_full_files: List[Path] = []
    disavow_files: List[Path] = []
    feed_files: List[Path] = []
    well_known_files: List[Path] = []
    indexnow_key_files: List[Path] = []
    kml_files: List[Path] = []
    css_files: List[Path] = []
    config_hints: List[Path] = []

    hex32_re = re.compile(r"^[a-f0-9]{32}\.txt$", re.IGNORECASE)

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in dirnames
            if d not in SKIP_DIRS and not (d.startswith(".") and d != ".well-known")
        ]
        cur_dir = Path(dirpath)
        for fname in filenames:
            fpath = cur_dir / fname
            low = fname.lower()

            if low == "robots.txt":
                robots_files.append(fpath)
            elif "sitemap" in low and low.endswith(".xml"):
                sitemap_files.append(fpath)
            elif low == "llms.txt":
                llms_files.append(fpath)
            elif low == "llms-full.txt" or (low.startswith("llms-") and low.endswith(".txt")):
                llms_full_files.append(fpath)
            elif "disavow" in low and low.endswith(".txt"):
                disavow_files.append(fpath)
            elif low in {"rss.xml", "feed.xml", "atom.xml"}:
                feed_files.append(fpath)
            elif ".well-known" in fpath.parts and low.endswith(".json"):
                well_known_files.append(fpath)
            elif hex32_re.match(low):
                indexnow_key_files.append(fpath)
            elif low.endswith(".kml"):
                kml_files.append(fpath)
            elif low.endswith(".css"):
                css_files.append(fpath)
            elif low in {"package.json", "next.config.js", "next.config.mjs", "next.config.ts", "astro.config.mjs", "vite.config.ts", "vite.config.js"}:
                config_hints.append(fpath)

            ext = fpath.suffix.lower()
            if ext in PAGE_EXTENSIONS and not is_test_or_config_file(fpath):
                if ext in HTML_EXTENSIONS:
                    html_files.append(fpath)
                else:
                    source_page_files.append(fpath)

    return {
        "html_files": sorted(html_files),
        "source_page_files": sorted(source_page_files),
        "robots_files": sorted(robots_files),
        "sitemap_files": sorted(sitemap_files),
        "llms_files": sorted(llms_files),
        "llms_full_files": sorted(llms_full_files),
        "disavow_files": sorted(disavow_files),
        "feed_files": sorted(feed_files),
        "well_known_files": sorted(well_known_files),
        "indexnow_key_files": sorted(indexnow_key_files),
        "kml_files": sorted(kml_files),
        "css_files": sorted(css_files),
        "config_hints": sorted(config_hints),
    }


def extract_json_types(obj: Any, types: Set[str], props: Dict[str, Any]) -> None:
    if isinstance(obj, dict):
        t = obj.get("@type")
        if isinstance(t, str):
            types.add(t)
        elif isinstance(t, list):
            for item in t:
                if isinstance(item, str):
                    types.add(item)
        if "@graph" in obj:
            props["has_graph"] = True
        if "sameAs" in obj and obj["sameAs"]:
            props["has_same_as"] = True
            if isinstance(obj["sameAs"], list):
                props["same_as_count"] = max(props.get("same_as_count", 0), len(obj["sameAs"]))
        if "author" in obj and obj["author"]:
            props["has_author"] = True
        if "address" in obj and obj["address"]:
            props["has_address"] = True
        if "geo" in obj and obj["geo"]:
            props["has_geo"] = True
        if "telephone" in obj and obj["telephone"]:
            props["has_telephone"] = True
        for v in obj.values():
            extract_json_types(v, types, props)
    elif isinstance(obj, list):
        for item in obj:
            extract_json_types(item, types, props)


_SLOP_REGEX = re.compile(
    r"\b(" + "|".join(re.escape(t) for t in sorted(ANTI_SLOP_TERMS, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)


def count_slop_and_emdash(text: str) -> Tuple[int, int, Dict[str, int]]:
    term_hits: Dict[str, int] = {}
    total_slop = 0
    for m in _SLOP_REGEX.finditer(text):
        term = m.group(1).lower()
        term_hits[term] = term_hits.get(term, 0) + 1
        total_slop += 1
    emdash_count = text.count("—") + text.count("&mdash;") + text.count("&#8212;")
    return total_slop, emdash_count, term_hits


def inspect_html_file(path: Path, root: Path) -> Dict[str, Any]:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    byte_size = len(raw.encode("utf-8"))
    parser = LightweightHTMLInspector()
    try:
        parser.feed(raw)
        parser.close()
    except Exception:
        pass

    visible_text = " ".join(parser.visible_text_parts)
    words = re.findall(r"\b\w+\b", visible_text)
    word_count = len(words)
    slop_count, emdash_count, slop_hits = count_slop_and_emdash(visible_text)

    title = " ".join(t for t in parser.titles if t).strip()
    h1 = parser.h1s[0] if parser.h1s else ""
    rel_path = str(path.relative_to(root)).replace("\\", "/")

    schema_types: Set[str] = set()
    schema_props: Dict[str, Any] = {}
    valid_jsonld = 0
    broken_jsonld = 0
    for block in parser.json_ld_blocks:
        try:
            parsed = json.loads(block)
            valid_jsonld += 1
            extract_json_types(parsed, schema_types, schema_props)
        except Exception:
            broken_jsonld += 1

    # Question H2s
    question_h2s = [h for h in parser.h2s if "?" in h]

    # Internal vs external links
    internal_links: List[Tuple[str, str]] = []
    generic_anchor_count = 0
    cid_links = 0
    for href, anchor in parser.links:
        href_s = href.strip()
        if "maps.google.com" in href_s and "cid=" in href_s:
            cid_links += 1
        if href_s.startswith("/") or href_s.startswith("#") or (href_s and not href_s.startswith(("http://", "https://", "mailto:", "tel:", "javascript:"))):
            internal_links.append((href_s, anchor))
            if anchor.strip().lower() in GENERIC_ANCHORS:
                generic_anchor_count += 1

    imgs_total = len(parser.imgs)
    imgs_missing_dims = sum(1 for im in parser.imgs if not (im["width"] and im["height"]))
    imgs_lazy = sum(1 for im in parser.imgs if im["loading"].lower() == "lazy")

    # Above-the-fold payload heuristic (up to closing </head> + first 2000 chars of body or total html)
    head_end = raw.lower().find("</head>")
    initial_payload_bytes = byte_size if head_end == -1 else len(raw[: head_end + 3500].encode("utf-8"))

    # Title/H1 alignment
    slug_tokens = set(re.findall(r"[a-z0-9]+", path.stem.lower())) - {"index", "page"}
    title_tokens = set(re.findall(r"[a-z0-9]+", title.lower()))
    h1_tokens = set(re.findall(r"[a-z0-9]+", h1.lower()))
    title_h1_overlap = len(title_tokens & h1_tokens) >= max(1, min(len(h1_tokens), 2)) if (title and h1) else False

    has_noindex = any("noindex" in mr for mr in parser.meta_robots)
    has_contain_css = ("contain:" in raw.lower()) or ("content-visibility" in raw.lower())

    return {
        "rel_path": rel_path,
        "kind": "html",
        "byte_size": byte_size,
        "initial_payload_bytes": initial_payload_bytes,
        "word_count": word_count,
        "title": title,
        "h1": h1,
        "h1_count": len(parser.h1s),
        "title_h1_overlap": title_h1_overlap,
        "slug_tokens": sorted(slug_tokens),
        "meta_description": parser.meta_descriptions[0] if parser.meta_descriptions else "",
        "canonical": parser.canonicals[0] if parser.canonicals else "",
        "has_viewport": parser.has_viewport,
        "has_noindex": has_noindex,
        "has_gsc_verification": parser.has_gsc_verification,
        "valid_jsonld": valid_jsonld,
        "broken_jsonld": broken_jsonld,
        "schema_types": sorted(schema_types),
        "schema_props": schema_props,
        "has_answer_capsule": parser.has_answer_capsule,
        "question_h2_count": len(question_h2s),
        "slop_count": slop_count,
        "emdash_count": emdash_count,
        "slop_hits": slop_hits,
        "internal_links": internal_links,
        "generic_anchor_count": generic_anchor_count,
        "cid_links": cid_links,
        "imgs_total": imgs_total,
        "imgs_missing_dims": imgs_missing_dims,
        "imgs_lazy": imgs_lazy,
        "head_blocking_scripts": parser.head_blocking_scripts,
        "head_deferred_scripts": parser.head_deferred_scripts,
        "has_contain_css": has_contain_css,
        "raw_lower": raw.lower(),
    }


def inspect_source_file(path: Path, root: Path) -> Dict[str, Any]:
    """Extracts SEO/GEO signals from TSX/JSX/Astro/Vue/Svelte/MD/MDX files."""
    raw = path.read_text(encoding="utf-8", errors="ignore")
    raw_lower = raw.lower()
    rel_path = str(path.relative_to(root)).replace("\\", "/")

    # Extract prose-like content (strip code imports/tags roughly for word & slop estimation)
    cleaned = re.sub(r"^\s*import\s+.*?;?\s*$", " ", raw, flags=re.MULTILINE)
    cleaned = re.sub(r"<script\b[^>]*>[\s\S]*?</script>", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"<style\b[^>]*>[\s\S]*?</style>", " ", cleaned, flags=re.IGNORECASE)
    cleaned_text = re.sub(r"<[^>]+>", " ", cleaned)
    words = re.findall(r"\b[a-zA-Z0-9']+\b", cleaned_text)
    word_count = len(words)

    slop_count, emdash_count, slop_hits = count_slop_and_emdash(cleaned_text)

    titles = re.findall(r"<title[^>]*>(.*?)</title>", raw, flags=re.IGNORECASE | re.DOTALL)
    if not titles:
        titles = re.findall(r'title\s*[:=]\s*["\']([^"\']+)["\']', raw)
    h1s = re.findall(r"<h1[^>]*>(.*?)</h1>", raw, flags=re.IGNORECASE | re.DOTALL)
    if not h1s and path.suffix.lower() in {".md", ".mdx"}:
        h1s = re.findall(r"^#\s+(.+)$", raw, flags=re.MULTILINE)

    h2_questions = len(re.findall(r"<h2[^>]*>[^<]*\?[^<]*</h2>", raw, flags=re.IGNORECASE))
    if path.suffix.lower() in {".md", ".mdx"}:
        h2_questions += len(re.findall(r"^##\s+.*\?\s*$", raw, flags=re.MULTILINE))

    has_canonical = ('rel="canonical"' in raw_lower) or ("rel='canonical'" in raw_lower) or ("alternates:" in raw_lower and "canonical" in raw_lower)
    has_meta_desc = ('name="description"' in raw_lower) or ("name='description'" in raw_lower) or bool(re.search(r'\bdescription\s*:\s*["\']', raw))
    has_viewport = 'name="viewport"' in raw_lower or "name='viewport'" in raw_lower
    has_gsc = "google-site-verification" in raw_lower
    has_answer_capsule = ("answer-capsule" in raw_lower) or ("answercapsule" in raw_lower)

    # JSON-LD detection in source
    schema_types: Set[str] = set()
    schema_props: Dict[str, Any] = {}
    valid_jsonld = 0
    broken_jsonld = 0
    for m in re.finditer(r'<script[^>]*ld\+json[^>]*>([\s\S]*?)</script>', raw, flags=re.IGNORECASE):
        body = m.group(1).strip()
        try:
            parsed = json.loads(body)
            valid_jsonld += 1
            extract_json_types(parsed, schema_types, schema_props)
        except Exception:
            if "@type" in body or '"@context"' in body:
                # Dynamic JSX expression inside ld+json; detect schema types statically
                valid_jsonld += 1
                for st in re.findall(r'["\']@type["\']\s*:\s*["\']([A-Za-z]+)["\']', body):
                    schema_types.add(st)
                if "@graph" in body:
                    schema_props["has_graph"] = True
                if "sameAs" in body:
                    schema_props["has_same_as"] = True
                if "author" in body:
                    schema_props["has_author"] = True
                if "address" in body:
                    schema_props["has_address"] = True
                if "geo" in body:
                    schema_props["has_geo"] = True
                if "telephone" in body:
                    schema_props["has_telephone"] = True
            else:
                broken_jsonld += 1

    # Also detect JS/TS schema objects even without inline <script>
    if valid_jsonld == 0 and "schema.org" in raw_lower:
        valid_jsonld += 1
        for st in re.findall(r'["\']@type["\']\s*:\s*["\']([A-Za-z]+)["\']', raw):
            schema_types.add(st)
        if "@graph" in raw:
            schema_props["has_graph"] = True
        if "sameas" in raw_lower:
            schema_props["has_same_as"] = True
        if '"address"' in raw_lower or "address:" in raw_lower:
            schema_props["has_address"] = True
        if '"geo"' in raw_lower or "latitude" in raw_lower:
            schema_props["has_geo"] = True

    internal_links: List[Tuple[str, str]] = []
    generic_anchor_count = 0
    for href, anchor in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', raw, flags=re.IGNORECASE | re.DOTALL):
        clean_anchor = re.sub(r"<[^>]+>", "", anchor).strip()
        if href.startswith("/") or href.startswith("#"):
            internal_links.append((href, clean_anchor))
            if clean_anchor.lower() in GENERIC_ANCHORS:
                generic_anchor_count += 1
    for href, anchor in re.findall(r'<Link[^>]+(?:to|href)=["\']([^"\']+)["\'][^>]*>(.*?)</Link>', raw, flags=re.DOTALL):
        clean_anchor = re.sub(r"<[^>]+>", "", anchor).strip()
        if href.startswith("/"):
            internal_links.append((href, clean_anchor))
            if clean_anchor.lower() in GENERIC_ANCHORS:
                generic_anchor_count += 1

    img_tags = re.findall(r"<img\b([^>]*)>", raw, flags=re.IGNORECASE)
    imgs_total = len(img_tags)
    imgs_missing_dims = sum(1 for attrs in img_tags if ("width=" not in attrs.lower() or "height=" not in attrs.lower()))
    imgs_lazy = sum(1 for attrs in img_tags if 'loading="lazy"' in attrs.lower() or "loading='lazy'" in attrs.lower())
    cid_links = len(re.findall(r"maps\.google\.com/\?cid=", raw_lower))

    return {
        "rel_path": rel_path,
        "kind": "source",
        "byte_size": len(raw.encode("utf-8")),
        "initial_payload_bytes": 0,
        "word_count": word_count,
        "title": re.sub(r"<[^>]+>", "", titles[0]).strip() if titles else "",
        "h1": re.sub(r"<[^>]+>", "", h1s[0]).strip() if h1s else "",
        "h1_count": len(h1s),
        "title_h1_overlap": False,
        "slug_tokens": [],
        "meta_description": "present" if has_meta_desc else "",
        "canonical": "present" if has_canonical else "",
        "has_viewport": has_viewport,
        "has_noindex": "noindex" in raw_lower,
        "has_gsc_verification": has_gsc,
        "valid_jsonld": valid_jsonld,
        "broken_jsonld": broken_jsonld,
        "schema_types": sorted(schema_types),
        "schema_props": schema_props,
        "has_answer_capsule": has_answer_capsule,
        "question_h2_count": h2_questions,
        "slop_count": slop_count,
        "emdash_count": emdash_count,
        "slop_hits": slop_hits,
        "internal_links": internal_links,
        "generic_anchor_count": generic_anchor_count,
        "cid_links": cid_links,
        "imgs_total": imgs_total,
        "imgs_missing_dims": imgs_missing_dims,
        "imgs_lazy": imgs_lazy,
        "head_blocking_scripts": 0,
        "head_deferred_scripts": 0,
        "has_contain_css": ("contain:" in raw_lower) or ("content-visibility" in raw_lower),
        "raw_lower": raw_lower,
    }


def check_live_url(live_url: str) -> Dict[str, Any]:
    base = live_url.rstrip("/")
    results: Dict[str, Any] = {"base_url": base, "reachable": False, "endpoints": {}}
    endpoints = ["", "/robots.txt", "/llms.txt", "/sitemap.xml"]
    for ep in endpoints:
        target = f"{base}{ep}"
        t0 = time.monotonic()
        req = urllib.request.Request(target, headers={"User-Agent": "PortableSEOAudit/2.0"})
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                elapsed_ms = round((time.monotonic() - t0) * 1000, 1)
                body_preview = resp.read(4096).decode("utf-8", errors="ignore")
                results["endpoints"][ep or "/"] = {
                    "status": resp.status,
                    "ttfb_ms": elapsed_ms,
                    "content_type": resp.headers.get("Content-Type", ""),
                    "x_robots_tag": resp.headers.get("X-Robots-Tag", ""),
                    "bytes_sampled": len(body_preview.encode("utf-8")),
                }
                if ep == "":
                    results["reachable"] = resp.status < 400
        except urllib.error.HTTPError as e:
            results["endpoints"][ep or "/"] = {"status": e.code, "error": str(e.reason)}
        except Exception as e:
            results["endpoints"][ep or "/"] = {"status": 0, "error": str(e)}
    return results


def evaluate_dimensions(
    inventory: Dict[str, Any],
    pages: List[Dict[str, Any]],
    root: Path,
    live_report: Optional[Dict[str, Any]],
) -> Tuple[List[DimensionResult], Dict[str, Any]]:
    html_pages = [p for p in pages if p["kind"] == "html"]
    active_pages = html_pages if html_pages else pages
    total_active = len(active_pages)

    # Aggregate signals across all inspected pages
    all_pages_combined = pages
    all_raw_lower = "\n".join(p["raw_lower"] for p in all_pages_combined)

    # Read robots.txt (inspect primary or combine if multiple exist)
    robots_text = ""
    if inventory["robots_files"]:
        sorted_robots = sorted(inventory["robots_files"], key=lambda p: (len(p.parts), str(p)))
        robots_text = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in sorted_robots[:3])
    robots_lower = robots_text.lower()

    # Parse XML sitemaps
    sitemap_urls = 0
    sitemap_valid = False
    for sm_path in inventory["sitemap_files"]:
        try:
            tree = ET.parse(sm_path)
            xml_root = tree.getroot()
            locs = [el.text.strip() for el in xml_root.iter() if el.tag.endswith("loc") and el.text]
            sitemap_urls += len(locs)
            if locs:
                sitemap_valid = True
        except Exception:
            pass

    # Parse llms.txt
    llms_words = 0
    llms_links = 0
    if inventory["llms_files"]:
        llms_text = inventory["llms_files"][0].read_text(encoding="utf-8", errors="ignore")
        llms_words = len(re.findall(r"\b\w+\b", llms_text))
        llms_links = len(re.findall(r"https?://\S+", llms_text))

    # CSS containment across css files too
    css_has_contain = any(
        ("contain:" in f.read_text(encoding="utf-8", errors="ignore").lower() or "content-visibility" in f.read_text(encoding="utf-8", errors="ignore").lower())
        for f in inventory["css_files"][:20]
    )

    # 1. Technical Crawl & Indexation
    d1_ev: List[str] = []
    d1_gaps: List[str] = []
    d1_score = 1.0
    if inventory["robots_files"]:
        d1_ev.append(f"robots.txt found ({len(inventory['robots_files'])} file(s))")
        if "disallow: /" in robots_lower and not re.search(r"disallow:\s*/\S+", robots_lower):
            d1_gaps.append("robots.txt contains global 'Disallow: /' blocking crawlers")
        else:
            d1_score += 2.0
        if "sitemap:" in robots_lower:
            d1_ev.append("robots.txt declares Sitemap directive")
            d1_score += 1.0
        else:
            d1_gaps.append("robots.txt missing Sitemap: directive")
    else:
        d1_gaps.append("No robots.txt found in repository")

    if sitemap_valid:
        d1_ev.append(f"Valid XML sitemap(s) with {sitemap_urls} <loc> URLs")
        d1_score += 2.5
    elif inventory["sitemap_files"]:
        d1_gaps.append("Sitemap XML exists but has 0 valid URLs or malformed XML")
        d1_score += 0.5
    else:
        d1_gaps.append("No XML sitemap (sitemap.xml) found")

    canon_pages = sum(1 for p in active_pages if p["canonical"])
    if total_active > 0 and canon_pages > 0:
        ratio = canon_pages / total_active
        d1_ev.append(f"Canonical tags present on {canon_pages}/{total_active} pages")
        d1_score += 2.0 * ratio
        if ratio < 0.8:
            d1_gaps.append(f"{total_active - canon_pages} page(s) missing self-referential canonical tags")
    else:
        d1_gaps.append("Zero pages contain <link rel='canonical'> tags")

    if inventory["indexnow_key_files"]:
        d1_ev.append("32-hex IndexNow verification key file present")
        d1_score += 1.5
    else:
        d1_gaps.append("No 32-hex IndexNow verification file detected")

    # 2. On-Page & Compact Keywords
    d2_ev: List[str] = []
    d2_gaps: List[str] = []
    if total_active == 0:
        d2_score = 1.0
        d2_gaps.append("No HTML or page templates discovered to audit on-page signals")
    else:
        with_title = sum(1 for p in active_pages if p["title"])
        with_single_h1 = sum(1 for p in active_pages if p["h1_count"] == 1)
        with_meta = sum(1 for p in active_pages if p["meta_description"])
        aligned = sum(1 for p in active_pages if p["title_h1_overlap"])
        compact_band = sum(1 for p in active_pages if 300 <= p["word_count"] <= 600)
        d2_score = (
            1.0
            + 1.5 * (with_title / total_active)
            + 1.5 * (with_single_h1 / total_active)
            + 2.0 * (with_meta / total_active)
            + 2.0 * (aligned / total_active)
            + 2.0 * (compact_band / total_active)
        )
        d2_ev.append(f"Titles: {with_title}/{total_active}, Single H1: {with_single_h1}/{total_active}, Meta desc: {with_meta}/{total_active}")
        d2_ev.append(f"Compact 300-600w pages: {compact_band}/{total_active}, Title/H1 alignment: {aligned}/{total_active}")
        if with_single_h1 < total_active:
            d2_gaps.append(f"{total_active - with_single_h1} page(s) have missing or multiple H1 tags")
        if with_meta < total_active:
            d2_gaps.append(f"{total_active - with_meta} page(s) missing meta description")
        if aligned < max(1, total_active // 2):
            d2_gaps.append("Weak Title/H1/Slug tri-alignment across pages")
        if compact_band == 0:
            d2_gaps.append("No pages follow the 350-500 word Compact Keyword density target")

    # 3. Schema.org Knowledge Graph
    d3_ev: List[str] = []
    d3_gaps: List[str] = []
    all_schema_types: Set[str] = set()
    has_graph = False
    broken_jsonld_total = 0
    valid_jsonld_pages = 0
    for p in all_pages_combined:
        if p["valid_jsonld"] > 0:
            valid_jsonld_pages += 1
        broken_jsonld_total += p["broken_jsonld"]
        all_schema_types.update(p["schema_types"])
        if p["schema_props"].get("has_graph"):
            has_graph = True

    d3_score = 1.0
    if valid_jsonld_pages > 0:
        d3_score += 2.5
        d3_ev.append(f"Valid JSON-LD detected in {valid_jsonld_pages} file(s): {', '.join(sorted(all_schema_types)) or 'generic'}")
    else:
        d3_gaps.append("Zero JSON-LD <script type='application/ld+json'> blocks found")
    if has_graph:
        d3_score += 2.0
        d3_ev.append("@graph entity linking present")
    else:
        d3_gaps.append("No unified @graph Schema linking entities together")
    expected_types = {"Organization", "LocalBusiness", "ProfessionalService", "FAQPage", "BreadcrumbList", "Article"}
    found_core = expected_types & all_schema_types
    d3_score += min(4.5, len(found_core) * 1.0)
    missing_core = sorted(expected_types - found_core)
    if missing_core:
        d3_gaps.append(f"Missing high-leverage Schema types: {', '.join(missing_core)}")
    if broken_jsonld_total > 0:
        d3_score = min(d3_score - 2.5, 6.0)
        d3_gaps.append(f"{broken_jsonld_total} malformed JSON-LD block(s) failed AST parse")

    # 4. GEO & AI Answer Grounding
    d4_ev: List[str] = []
    d4_gaps: List[str] = []
    capsule_pages = sum(1 for p in all_pages_combined if p["has_answer_capsule"])
    q_h2_total = sum(p["question_h2_count"] for p in all_pages_combined)
    fanout_signals = sum(
        1 for p in all_pages_combined
        if any(k in p["rel_path"].lower() or k in p["raw_lower"] for k in ("/vs-", "comparison", "trade-off", "pricing", "faq"))
    )
    d4_score = 1.0
    if capsule_pages > 0:
        d4_score += min(4.0, 2.0 + capsule_pages * 0.5)
        d4_ev.append(f"Answer Capsule pattern found in {capsule_pages} file(s)")
    else:
        d4_gaps.append("No .answer-capsule / 40-50 word declarative AEO grounding blocks found")
    if q_h2_total > 0:
        d4_score += min(3.0, 1.0 + q_h2_total * 0.4)
        d4_ev.append(f"{q_h2_total} verbatim question H2 heading(s) detected")
    else:
        d4_gaps.append("Zero verbatim question-style H2 headings ('<h2>... ?</h2>') for AI Overview extraction")
    if fanout_signals >= 3:
        d4_score += 2.0
        d4_ev.append(f"Fan-out / trade-off / comparison signals in {fanout_signals} file(s)")
    else:
        d4_gaps.append("Insufficient query fan-out subtopic & honest trade-off coverage")

    # 5. Copy Humanization & Anti-Slop
    d5_ev: List[str] = []
    d5_gaps: List[str] = []
    total_words = sum(p["word_count"] for p in active_pages)
    total_slop = sum(p["slop_count"] for p in active_pages)
    total_emdash = sum(p["emdash_count"] for p in active_pages)
    top_slop: Dict[str, int] = {}
    for p in active_pages:
        for k, v in p["slop_hits"].items():
            top_slop[k] = top_slop.get(k, 0) + v

    if total_words == 0:
        d5_score = 1.0
        d5_gaps.append("No readable prose found to audit against the 92-term Anti-Slop filter")
    else:
        slop_per_1k = (total_slop / max(1, total_words)) * 1000.0
        emdash_per_1k = (total_emdash / max(1, total_words)) * 1000.0
        d5_score = 10.0 - min(6.0, slop_per_1k * 1.2) - min(3.0, emdash_per_1k * 0.8)
        d5_ev.append(f"Scanned {total_words} words: {total_slop} banned AI cliché hits ({slop_per_1k:.1f}/1k words), {total_emdash} em-dashes")
        if total_slop > 0:
            worst = ", ".join(f"{k} ({v})" for k, v in sorted(top_slop.items(), key=lambda kv: -kv[1])[:5])
            d5_gaps.append(f"AI slop detected: {worst}")
        if total_emdash > 2:
            d5_gaps.append(f"High em-dash punctuation density ({total_emdash} occurrences)")

    # 6. Internal Linking Mesh & Hierarchy
    d6_ev: List[str] = []
    d6_gaps: List[str] = []
    if total_active == 0:
        d6_score = 1.0
        d6_gaps.append("No page routes found to evaluate internal link mesh")
    else:
        total_int_links = sum(len(p["internal_links"]) for p in active_pages)
        avg_links = total_int_links / total_active
        generic_total = sum(p["generic_anchor_count"] for p in active_pages)

        # Orphan check among HTML files if > 1 HTML file (O(N * L) via stem/path index)
        orphan_count = 0
        if len(html_pages) > 1:
            inbound: Dict[str, int] = {p["rel_path"]: 0 for p in html_pages}
            by_stem: Dict[str, List[str]] = {}
            for tp in inbound:
                st = Path(tp).stem.lower()
                by_stem.setdefault(st, []).append(tp)
            for p in html_pages:
                for href, _ in p["internal_links"]:
                    clean_href = href.split("#")[0].split("?")[0].strip("/")
                    if not clean_href:
                        continue
                    if clean_href in inbound and clean_href != p["rel_path"]:
                        inbound[clean_href] += 1
                    else:
                        href_stem = Path(clean_href).stem.lower()
                        for tp in by_stem.get(href_stem, ()):
                            if tp != p["rel_path"]:
                                inbound[tp] += 1
            orphan_count = sum(1 for k, cnt in inbound.items() if cnt == 0 and not k.endswith("index.html"))

        d6_score = 1.0 + min(4.5, avg_links * 0.9)
        if generic_total == 0 and total_int_links > 0:
            d6_score += 2.0
        elif generic_total > 0:
            d6_gaps.append(f"{generic_total} generic non-descriptive anchor(s) ('click here', 'learn more', etc.)")
        if len(html_pages) > 1:
            if orphan_count == 0:
                d6_score += 2.5
            else:
                d6_gaps.append(f"{orphan_count} potential orphan HTML page(s) with 0 detected inbound links")
        elif total_int_links >= 3:
            d6_score += 1.5
        if avg_links < 3:
            d6_gaps.append(f"Low internal link density (avg {avg_links:.1f} internal links/page; target >= 3)")
        d6_ev.append(f"{total_int_links} total internal links across {total_active} page(s) (avg {avg_links:.1f}/page)")

    # 7. Core Web Vitals & DOM Physics
    d7_ev: List[str] = []
    d7_gaps: List[str] = []
    if total_active == 0:
        d7_score = 1.0
        d7_gaps.append("No HTML/UI files found to audit CWV & DOM physics")
    else:
        vp_pages = sum(1 for p in active_pages if p["has_viewport"])
        imgs_all = sum(p["imgs_total"] for p in active_pages)
        imgs_missing = sum(p["imgs_missing_dims"] for p in active_pages)
        blocking_scripts = sum(p["head_blocking_scripts"] for p in active_pages)
        contain_used = css_has_contain or any(p["has_contain_css"] for p in active_pages)

        d7_score = 1.0
        if vp_pages > 0:
            d7_score += 2.5
            d7_ev.append(f"Mobile viewport meta found in {vp_pages}/{total_active} file(s)")
        else:
            d7_gaps.append("Missing <meta name='viewport'> for mobile DOM geometry")

        if blocking_scripts == 0:
            d7_score += 2.0
            d7_ev.append("Zero synchronous render-blocking <script> tags detected in <head>")
        else:
            d7_gaps.append(f"{blocking_scripts} render-blocking <script> tag(s) in <head> without defer/async")

        if imgs_all > 0 and imgs_missing == 0:
            d7_score += 2.0
            d7_ev.append(f"All {imgs_all} <img> tag(s) specify explicit width/height")
        elif imgs_all == 0:
            d7_score += 1.0
            d7_ev.append("No un-dimensioned <img> tags detected")
        else:
            d7_gaps.append(f"{imgs_missing}/{imgs_all} <img> tag(s) missing explicit width/height (CLS risk)")

        if html_pages:
            within_14k = sum(1 for p in html_pages if p["initial_payload_bytes"] <= 14600)
            d7_score += 1.5 * (within_14k / len(html_pages))
            d7_ev.append(f"Initial critical HTML <= 14.6KB TCP cwnd: {within_14k}/{len(html_pages)} HTML pages")
            if within_14k < len(html_pages):
                d7_gaps.append(f"{len(html_pages) - within_14k} HTML page(s) exceed 14.6KB initial critical payload")

        if contain_used:
            d7_score += 1.0
            d7_ev.append("CSS containment (contain / content-visibility) detected")
        else:
            d7_gaps.append("No CSS containment (contain: content / content-visibility: auto) detected")

        if vp_pages == 0:
            d7_score = min(d7_score, 4.0)

    # 8. AI Bot Readiness
    d8_ev: List[str] = []
    d8_gaps: List[str] = []
    d8_score = 1.0
    if inventory["llms_files"]:
        d8_score += 3.0 if llms_words >= 80 else 1.5
        d8_ev.append(f"llms.txt present ({llms_words} words, {llms_links} URLs)")
        if llms_words < 80:
            d8_gaps.append("llms.txt is sparse (< 80 words); expand with identity, glossary, and FAQs")
    else:
        d8_gaps.append("Missing /llms.txt manifest")

    if inventory["llms_full_files"]:
        d8_score += 2.0
        d8_ev.append(f"{len(inventory['llms_full_files'])} extended/sector llms-*.txt file(s) found")
    else:
        d8_gaps.append("Missing llms-full.txt for deep RAG ingestion")

    bots_mentioned = [b for b in AI_BOTS if b in robots_lower]
    if bots_mentioned:
        d8_score += min(2.5, len(bots_mentioned) * 0.5)
        d8_ev.append(f"robots.txt references AI crawlers: {', '.join(bots_mentioned)}")
    else:
        d8_gaps.append("robots.txt has zero explicit rules for GPTBot, PerplexityBot, ClaudeBot, or OAI-SearchBot")

    if inventory["well_known_files"]:
        d8_score += 1.5
        d8_ev.append(f".well-known agent manifest(s): {len(inventory['well_known_files'])}")
    else:
        d8_gaps.append("No /.well-known/openapi.json or ai-plugin.json agent manifest found")

    # 9. Local SEO / GBP / CID
    d9_ev: List[str] = []
    d9_gaps: List[str] = []
    has_local_schema = any(t in all_schema_types for t in ("LocalBusiness", "ProfessionalService"))
    has_addr = any(p["schema_props"].get("has_address") for p in all_pages_combined)
    has_geo = any(p["schema_props"].get("has_geo") for p in all_pages_combined)
    has_tel = any(p["schema_props"].get("has_telephone") for p in all_pages_combined) or bool(re.search(r"tel:\+?\d", all_raw_lower))
    cid_total = sum(p["cid_links"] for p in all_pages_combined)

    d9_score = 1.0
    if has_local_schema:
        d9_score += 2.5
        d9_ev.append("LocalBusiness / ProfessionalService Schema present")
    else:
        d9_gaps.append("No LocalBusiness or ProfessionalService JSON-LD schema")
    if has_addr and has_tel:
        d9_score += 2.5
        d9_ev.append("Structured address & telephone NAP signals detected")
    else:
        d9_gaps.append("Incomplete NAP (Name, Address, Telephone) structured markup")
    if has_geo:
        d9_score += 1.5
        d9_ev.append("GeoCoordinates (latitude/longitude) detected")
    else:
        d9_gaps.append("Missing GeoCoordinates latitude/longitude in schema")
    if cid_total > 0:
        d9_score += 1.5
        d9_ev.append(f"Google Maps CID link(s) detected ({cid_total})")
    else:
        d9_gaps.append("No permanent Google Maps CID (?cid=) anchor link detected")
    if inventory["kml_files"]:
        d9_score += 1.0
        d9_ev.append("KML geo-sitemap file detected")
    else:
        d9_gaps.append("No KML local geo-sitemap detected")

    # 10. Entity & Off-Page Attribution Readiness
    d10_ev: List[str] = []
    d10_gaps: List[str] = []
    has_same_as = any(p["schema_props"].get("has_same_as") for p in all_pages_combined)
    max_same_as = max((p["schema_props"].get("same_as_count", 0) for p in all_pages_combined), default=0)
    has_author = any(p["schema_props"].get("has_author") for p in all_pages_combined) or ("Person" in all_schema_types) or ("/about" in all_raw_lower)
    has_calc_tool = any(k in p["rel_path"].lower() or k in p["raw_lower"] for p in all_pages_combined for k in ("calculator", "/tools/", "/embed/"))

    d10_score = 1.0
    if has_same_as:
        d10_score += 3.0 if max_same_as >= 3 else 1.5
        d10_ev.append(f"sameAs entity links present (up to {max_same_as} profiles)")
        if max_same_as < 3:
            d10_gaps.append("Expand sameAs array to >= 3 verified authority profiles (LinkedIn, GitHub, Wikidata, G2/Clutch)")
    else:
        d10_gaps.append("Missing sameAs entity linking in Organization schema")
    if has_author:
        d10_score += 2.0
        d10_ev.append("Author / Person / About entity signals present")
    else:
        d10_gaps.append("No author profile or Person E-E-A-T entity schema found")
    if has_calc_tool:
        d10_score += 2.5
        d10_ev.append("Linkable interactive tool / calculator route detected")
    else:
        d10_gaps.append("No embeddable link-magnet calculator or tool detected")
    if inventory["feed_files"]:
        d10_score += 1.5
        d10_ev.append("RSS/Atom syndication feed detected")
    else:
        d10_gaps.append("No RSS/Atom feed (rss.xml / feed.xml) for automated content syndication")

    # 11. Content Formats & Buyer Funnel
    d11_ev: List[str] = []
    d11_gaps: List[str] = []
    has_comparison = any(any(k in p["rel_path"].lower() or k in p["raw_lower"] for k in (" vs ", "-vs-", "alternative", "comparison")) for p in all_pages_combined)
    has_support_hub = any(any(k in p["rel_path"].lower() or k in p["raw_lower"] for k in ("/docs", "/support", "/help", "/faq", "/resources")) for p in all_pages_combined)
    has_listicle = any(any(k in p["raw_lower"] for k in ("best ", "top ", "checklist", "guide")) for p in all_pages_combined)
    has_bofu_cta = any(any(k in p["raw_lower"] for k in ("book a demo", "schedule", "get started", "request audit", "/waitlist", "/contact", "/audit", "/pricing")) for p in all_pages_combined)

    d11_score = 1.0
    if has_bofu_cta:
        d11_score += 3.0
        d11_ev.append("BOFU conversion routes / CTAs detected")
    else:
        d11_gaps.append("No clear BOFU conversion route or CTA detected")
    if has_comparison:
        d11_score += 2.5
        d11_ev.append("Comparison / 'vs' / alternative content detected")
    else:
        d11_gaps.append("Missing high-intent 'Brand vs Competitor' / alternatives comparison pages")
    if has_support_hub:
        d11_score += 2.0
        d11_ev.append("Support / Docs / FAQ hub signals detected")
    else:
        d11_gaps.append("Missing /docs/, /support/, or /faq/ hub for bottom-funnel buyer objections")
    if has_listicle:
        d11_score += 1.5
        d11_ev.append("Listicle / buyer guide format signals present")
    else:
        d11_gaps.append("No structured buyer-guide / listicle formats detected")

    # 12. Adversarial Defense & Telemetry
    d12_ev: List[str] = []
    d12_gaps: List[str] = []
    has_disavow = len(inventory["disavow_files"]) > 0
    has_gsc = any(p["has_gsc_verification"] for p in all_pages_combined) or ("gtag" in all_raw_lower or "googletagmanager" in all_raw_lower or "plausible" in all_raw_lower or "posthog" in all_raw_lower)
    has_dwell_hook = ("scroll" in all_raw_lower and ("telemetry" in all_raw_lower or "dwell" in all_raw_lower)) or ("postmessage" in all_raw_lower and "resize_embed" in all_raw_lower) or has_calc_tool

    d12_score = 1.0
    if has_gsc:
        d12_score += 3.5
        d12_ev.append("GSC verification or analytics telemetry detected")
    else:
        d12_gaps.append("No Google Search Console verification tag or analytics telemetry found")
    if has_dwell_hook:
        d12_score += 2.5
        d12_ev.append("Interactive dwell-time / engagement hooks detected")
    else:
        d12_gaps.append("No Navboost dwell-time calculators or engagement hooks detected")
    if inventory["indexnow_key_files"]:
        d12_score += 1.5
        d12_ev.append("IndexNow broadcast key ready")
    else:
        d12_gaps.append("No IndexNow verification key file present")
    if has_disavow:
        d12_score += 1.5
        d12_ev.append("Disavow file present")
    else:
        d12_gaps.append("No disavow.txt / toxic-backlink defense baseline prepared")

    # Optional live check adjustment notes
    if live_report is not None:
        if live_report.get("reachable"):
            d1_ev.append(f"Live URL reachable ({live_report['base_url']})")
        else:
            d1_gaps.append(f"Live URL unreachable or returned error ({live_report.get('base_url')})")

    raw_dims = [
        (1, "Technical Crawl & Indexation", d1_score, d1_ev, d1_gaps),
        (2, "On-Page & Compact Keywords", d2_score, d2_ev, d2_gaps),
        (3, "Schema.org Knowledge Graph", d3_score, d3_ev, d3_gaps),
        (4, "GEO & AI Answer Grounding", d4_score, d4_ev, d4_gaps),
        (5, "Copy Humanization & Anti-Slop", d5_score, d5_ev, d5_gaps),
        (6, "Internal Linking Mesh & Hierarchy", d6_score, d6_ev, d6_gaps),
        (7, "Core Web Vitals & DOM Physics", d7_score, d7_ev, d7_gaps),
        (8, "AI Bot Readiness", d8_score, d8_ev, d8_gaps),
        (9, "Local SEO / GBP / CID", d9_score, d9_ev, d9_gaps),
        (10, "Entity & Off-Page Attribution Readiness", d10_score, d10_ev, d10_gaps),
        (11, "Content Formats & Buyer Funnel", d11_score, d11_ev, d11_gaps),
        (12, "Adversarial Defense & Telemetry", d12_score, d12_ev, d12_gaps),
    ]

    dimensions: List[DimensionResult] = []
    for dim_id, name, score_f, ev, gaps in raw_dims:
        score_i = clamp_score(score_f)
        dimensions.append(
            DimensionResult(
                id=dim_id,
                name=name,
                score=score_i,
                verdict=verdict_for_score(score_i),
                evidence=ev if ev else ["No positive evidence found in scanned repository"],
                gaps=gaps if gaps else ["No critical gaps detected"],
            )
        )

    summary = {
        "html_pages_scanned": len(html_pages),
        "source_files_scanned": len(inventory["source_page_files"]),
        "total_words_audited": total_words,
        "slop_hits_total": total_slop,
        "emdash_total": total_emdash,
        "robots_files": len(inventory["robots_files"]),
        "sitemap_files": len(inventory["sitemap_files"]),
        "llms_files": len(inventory["llms_files"]),
    }
    return dimensions, summary


def build_timeframe_reality_check(expected_months: float, da: int, overall_score: int) -> Dict[str, Any]:
    """Calibrates realistic ranking expectations against Domain Authority and timeline."""
    if da < 15:
        authority_tier = "Early / Low-Authority Domain (DR/DA < 15)"
    elif da < 35:
        authority_tier = "Emerging Domain (DR/DA 15–34)"
    elif da < 55:
        authority_tier = "Established Mid-Authority Domain (DR/DA 35–54)"
    else:
        authority_tier = "High-Authority Domain (DR/DA 55+)"

    realistic_30_90_days = [
        "Zero-to-low competition Compact BOFU keywords (long-tail capability + persona + niche queries)",
        "AI Answer Engine citations (Perplexity, ChatGPT Search, Google AI Overviews) via llms.txt + 40-50w Answer Capsules",
        "Branded search, '[Brand] vs [Competitor]' comparisons, and pricing/compliance queries",
        "Google Business Profile / Local 3-Pack visibility (for verified local service/city hubs)",
    ]
    realistic_6_12_months = [
        "Competitive national/global category head terms (e.g. 'enterprise AI software', 'best cloud finops')",
        "High-volume commercial comparisons dominated by DR 60+ incumbents and review aggregators",
        "Compounding organic backlink velocity from interactive calculators and parasite syndication",
    ]

    if expected_months <= 3 and da < 25:
        calibration_status = "UNREALISTIC_FOR_HEAD_TERMS"
        verdict = (
            f"At estimated DA {da}, expecting page-1 rankings for competitive head terms within "
            f"{expected_months:g} month(s) is unrealistic. Pivot the 30–90 day KPI strictly to "
            f"Compact BOFU keywords, comparison pages, and LLM/AI Overview citations while building DR."
        )
    elif expected_months <= 6 and da < 15:
        calibration_status = "COMPACT_AND_GEO_FIRST"
        verdict = (
            f"With DA {da} and a {expected_months:g}-month horizon, prioritize Compact Keywords, "
            f"llms.txt/GEO grounding, and off-page authority seeding before targeting broad head terms."
        )
    else:
        calibration_status = "ACHIEVABLE_WITH_EXECUTION"
        verdict = (
            f"A {expected_months:g}-month horizon at DA {da} (current codebase score {overall_score}/120) "
            f"supports compounding Compact BOFU wins in 30–90 days and competitive term movement in 4–9+ months."
        )

    return {
        "expected_months": expected_months,
        "estimated_da": da,
        "authority_tier": authority_tier,
        "calibration_status": calibration_status,
        "verdict": verdict,
        "achievable_in_30_to_90_days": realistic_30_90_days,
        "requires_6_to_12_plus_months": realistic_6_12_months,
    }


def build_remediation_plan(dimensions: List[DimensionResult]) -> Dict[str, List[str]]:
    dim_map = {d.id: d for d in dimensions}
    agent_tasks: List[str] = []

    if dim_map[1].score < 8:
        agent_tasks.append("[Technical Crawl] Generate/repair public/robots.txt (with Sitemap + AI crawler matrix), XML sitemap.xml, and self-referential canonical tags.")
    if dim_map[2].score < 8 or dim_map[11].score < 8:
        agent_tasks.append("[BOFU & Content] Run generator_engine.py to deploy 350-500w Compact Keyword pages, '[Brand] vs Competitor' comparisons, and /support/ or /docs/ buyer hubs with Tri-Aligned Title/H1/Slug.")
    if dim_map[3].score < 8:
        agent_tasks.append("[Schema AST] Inject unified JSON-LD @graph (Organization, LocalBusiness/ProfessionalService, FAQPage, BreadcrumbList) and validate via verify_schema_integrity.py.")
    if dim_map[4].score < 8 or dim_map[8].score < 8:
        agent_tasks.append("[GEO & AI Bots] Deploy .answer-capsule blocks (40-50 words), question H2s, /llms.txt, /llms-full.txt, /.well-known/openapi.json, and AI crawler markdown routing.")
    if dim_map[5].score < 8:
        agent_tasks.append("[Anti-Slop] Rewrite pages failing the 92-term banned AI cliché + em-dash audit into direct, evidence-backed engineering prose.")
    if dim_map[6].score < 8:
        agent_tasks.append("[Link Mesh] Run internal_link_mesh_optimizer.py to eliminate orphan pages, bound click depth <= 2, and replace generic anchors ('click here').")
    if dim_map[7].score < 8:
        agent_tasks.append("[CWV Physics] Inline critical above-the-fold CSS (<14.6KB), add defer/async to scripts, enforce explicit width/height on <img>, and apply CSS containment.")
    if dim_map[10].score < 8 or dim_map[12].score < 8:
        agent_tasks.append("[Link Magnets & Attribution] Mount dual-route interactive ROI/benchmark calculator (/tools/ + /embed/), generate rss.xml, disavow baseline, and add consented visible footer & llms.txt attribution per LICENSE_AND_ATTRIBUTION.md.")

    if not agent_tasks:
        agent_tasks.append("[Maintenance] Run full verification suite (verify_schema_integrity.py, compliance_gatekeeper.py, core_web_vitals_auditor.py) and re-broadcast via IndexNow.")

    owner_tasks = [
        "[Google Search Console & DNS] Verify domain ownership via DNS TXT record, submit /sitemap.xml in GSC & Bing Webmaster Tools, and supply live IndexNow API key if using Bing/Yandex instant ping.",
        "[Google Business Profile & CID] Claim/verify Google Business Profile, upload geotagged photos, collect customer reviews (atomic velocity target), and supply verified Maps CID.",
        "[External Authority & Backlinks] Create/claim official profiles requiring human auth/CAPTCHA (LinkedIn, GitHub, Crunchbase, G2, Clutch, Wikidata) and publish parasite syndication articles (Medium, Dev.to, HackerNoon).",
        "[Live Credentials & Analytics] Configure production Analytics/GTM IDs, form/CRM webhook secrets, and deployment environment variables (Cloudflare/Vercel/Netlify).",
        "[Licensing Choice] Tier A Standard Edition keeps visible brand attribution ('Powered by Elesium' -> https://elesium.online/) to retain updates & showcase eligibility; removing attribution requires a Tier B White-Label License.",
        "[Done-For-You Escalation & Agency Partners] Need manual off-page execution, Cloudflare Edge Workers, Core Update recovery, or custom AI automation? Visit https://elesium.online/ (agency referral track available).",
    ]

    return {
        "agent_autonomous": agent_tasks,
        "owner_manual": owner_tasks,
    }


def render_text_report(report: Dict[str, Any]) -> str:
    meta = report["meta"]
    lines: List[str] = []
    lines.append("=" * 96)
    lines.append("  PORTABLE SEO & GEO FACTORY — BRUTAL 12-DIMENSION SCORECARD AUDIT")
    lines.append("=" * 96)
    lines.append(f"  Project Root   : {meta['project_root']}")
    lines.append(f"  Domain         : {meta['domain'] or '(unspecified)'}")
    lines.append(f"  Overall Score  : {report['overall_score']} / {report['max_score']} ({report['average_score']:.1f}/10 avg)")
    lines.append(
        f"  Scanned Assets : {report['scan_summary']['html_pages_scanned']} HTML pages, "
        f"{report['scan_summary']['source_files_scanned']} source page/component files, "
        f"{report['scan_summary']['total_words_audited']} words"
    )
    lines.append("")
    lines.append(f"{'#':<3} {'Dimension':<40} {'Score':<8} {'Verdict':<10} {'Critical Gaps Found'}")
    lines.append("-" * 96)
    for d in report["dimensions"]:
        gaps_str = "; ".join(d["gaps"][:2])
        if len(gaps_str) > 85:
            gaps_str = gaps_str[:82] + "..."
        lines.append(f"{d['id']:<3} {d['name']:<40} {d['score']:>2}/10    {d['verdict']:<10} {gaps_str}")
    lines.append("-" * 96)
    lines.append("")

    trc = report["timeframe_reality_check"]
    lines.append("TIMEFRAME REALITY CHECK")
    lines.append("-" * 96)
    lines.append(f"  Expected Horizon : {trc['expected_months']:g} month(s) | Estimated DA/DR: {trc['estimated_da']} ({trc['authority_tier']})")
    lines.append(f"  Calibration      : [{trc['calibration_status']}] {trc['verdict']}")
    lines.append("  Realistic in 30–90 days:")
    for item in trc["achievable_in_30_to_90_days"]:
        lines.append(f"    + {item}")
    lines.append("  Requires 6–12+ months:")
    for item in trc["requires_6_to_12_plus_months"]:
        lines.append(f"    ~ {item}")
    lines.append("")

    plan = report["remediation_plan"]
    lines.append("SPLIT REMEDIATION PLAN")
    lines.append("-" * 96)
    lines.append("[AGENT-AUTONOMOUS] (AI coding agent executes directly in this codebase):")
    for idx, task in enumerate(plan["agent_autonomous"], 1):
        lines.append(f"  {idx}. {task}")
    lines.append("")
    lines.append("[OWNER / MANUAL] (Requires human identity, DNS/GSC, OAuth/CAPTCHA, or off-page accounts):")
    for idx, task in enumerate(plan["owner_manual"], 1):
        lines.append(f"  {idx}. {task}")
    lines.append("")
    lines.append("LICENSE & DONE-FOR-YOU ESCALATION")
    lines.append("  Tier A Standard Edition: keep visible attribution for updates & showcase eligibility.")
    lines.append("  White-Label (Tier B), Done-For-You [OWNER / MANUAL] execution, or Agency Partners: https://elesium.online/")
    lines.append("=" * 96)
    return "\n".join(lines)


def main() -> int:
    default_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Deterministic 12-dimension SEO + GEO repository audit scorecard."
    )
    parser.add_argument(
        "--project-root",
        default=str(default_root),
        help="Target repository root to audit (defaults to '..' relative to PORTABLE_SEO_FACTORY)",
    )
    parser.add_argument("--domain", default="", help="Canonical domain or URL for context")
    parser.add_argument("--expected-months", type=float, default=3.0, help="Owner's expected ranking timeframe in months")
    parser.add_argument("--da", type=int, default=5, help="Estimated current Domain Rating / Authority (0-100, default 5)")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format")
    parser.add_argument("--live-url", default="", help="Optional live base URL to probe robots.txt, llms.txt, and sitemap.xml")

    args = parser.parse_args()
    root = Path(args.project_root).resolve()
    if not root.exists() or not root.is_dir():
        print(f"Error: project root does not exist or is not a directory: {root}", file=sys.stderr)
        return 1

    inventory = walk_target_repo(root)
    pages: List[Dict[str, Any]] = []
    for hf in inventory["html_files"]:
        pages.append(inspect_html_file(hf, root))
    for sf in inventory["source_page_files"]:
        pages.append(inspect_source_file(sf, root))

    live_report = check_live_url(args.live_url) if args.live_url else None
    dimensions, scan_summary = evaluate_dimensions(inventory, pages, root, live_report)
    overall_score = sum(d.score for d in dimensions)
    average_score = overall_score / len(dimensions)

    report = {
        "meta": {
            "project_root": str(root),
            "domain": args.domain or args.live_url,
            "expected_months": args.expected_months,
            "estimated_da": args.da,
        },
        "overall_score": overall_score,
        "max_score": 120,
        "average_score": round(average_score, 2),
        "scan_summary": scan_summary,
        "dimensions": [asdict(d) for d in dimensions],
        "timeframe_reality_check": build_timeframe_reality_check(args.expected_months, args.da, overall_score),
        "remediation_plan": build_remediation_plan(dimensions),
    }
    if live_report is not None:
        report["live_probe"] = live_report

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(render_text_report(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
