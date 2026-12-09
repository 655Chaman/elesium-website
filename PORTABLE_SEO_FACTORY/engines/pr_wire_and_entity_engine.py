#!/usr/bin/env python3
"""PR Wire Newsroom & Multi-Format Entity Syndication Engine.

Unified, parameterized engine merging:
1. /news/ Newsroom Hub + individual AP-style NewsArticle HTML pages + /news/feed.xml (RSS 2.0)
   + pr_wire_dispatch_payload.json generated from markdown release files.
2. llms-full.txt grounding manifest + entity-graph.json + citations.bib.
3. W3C RDF Turtle (.ttl), N-Triples (.nt), and JSON-LD (.jsonld) knowledge triples.
4. MediaWiki Wikitext infobox article (.wiki) for open-wiki entity corroboration.
5. Optional zero-width HMAC steganographic watermarking driven solely by the
   PORTABLE_WATERMARK_KEY environment variable (never hardcoded).
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import html
import json
import os
import re
import sys
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV_WATERMARK_KEY = "PORTABLE_WATERMARK_KEY"

ZW_ZERO = "\u200B"
ZW_ONE = "\u200C"
ZW_DELIM = "\u200D"
ZW_SENTINEL = "\uFEFF"


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-") or "entity"


def text_to_zero_width(data_str: str) -> str:
    """Encodes a UTF-8 string into zero-width Unicode characters."""
    byte_tokens: List[str] = []
    for byte in data_str.encode("utf-8"):
        bits = f"{byte:08b}"
        byte_tokens.append("".join(ZW_ONE if b == "1" else ZW_ZERO for b in bits))
    return ZW_SENTINEL + ZW_DELIM.join(byte_tokens) + ZW_SENTINEL


def zero_width_to_text(zw_str: str) -> str:
    """Extracts and decodes a zero-width watermark payload."""
    start = zw_str.find(ZW_SENTINEL)
    if start == -1:
        return ""
    end = zw_str.find(ZW_SENTINEL, start + len(ZW_SENTINEL))
    if end == -1:
        return ""
    payload = zw_str[start + len(ZW_SENTINEL) : end]
    decoded = bytearray()
    for chunk in payload.split(ZW_DELIM):
        if not chunk:
            continue
        bits = "".join("1" if ch == ZW_ONE else "0" for ch in chunk if ch in (ZW_ZERO, ZW_ONE))
        if len(bits) == 8:
            decoded.append(int(bits, 2))
    return decoded.decode("utf-8", errors="ignore")


def generate_watermark_payload(
    brand_name: str,
    canonical_url: str,
    secret_key: str,
) -> Tuple[str, str]:
    """Builds an HMAC-SHA256 signed payload and its zero-width representation."""
    if not secret_key:
        raise ValueError(f"{ENV_WATERMARK_KEY} must be non-empty when watermarking is enabled.")
    raw_sig = f"AUTHOR:{brand_name.strip()}|CANONICAL:{canonical_url.strip()}"
    mac = hmac.new(secret_key.encode("utf-8"), raw_sig.encode("utf-8"), hashlib.sha256).hexdigest()[:16]
    full_sig = f"{raw_sig}|HMAC:{mac}"
    return full_sig, text_to_zero_width(full_sig)


def verify_watermark_payload(scraped_text: str, secret_key: str) -> Tuple[bool, Dict[str, Any]]:
    """Verifies a zero-width HMAC watermark against PORTABLE_WATERMARK_KEY."""
    extracted = zero_width_to_text(scraped_text)
    if not extracted:
        return False, {"verified": False, "error": "No zero-width watermark found"}
    parts = extracted.split("|")
    data_parts = [p for p in parts if not p.startswith("HMAC:")]
    hmac_part = next((p.split(":", 1)[-1] for p in parts if p.startswith("HMAC:")), "")
    if not hmac_part:
        return False, {"verified": False, "error": "Missing HMAC field"}
    raw_sig = "|".join(data_parts)
    expected = hmac.new(secret_key.encode("utf-8"), raw_sig.encode("utf-8"), hashlib.sha256).hexdigest()[:16]
    valid = hmac.compare_digest(hmac_part, expected)
    return valid, {
        "verified": valid,
        "author": next((p.split(":", 1)[-1] for p in parts if p.startswith("AUTHOR:")), ""),
        "canonical_url": next((p.split(":", 1)[-1] for p in parts if p.startswith("CANONICAL:")), ""),
        "hmac_signature": hmac_part,
        "expected_hmac": expected,
    }


def _strip_existing_watermark(text: str) -> str:
    pattern = f"{ZW_SENTINEL}[^{ZW_SENTINEL}]+{ZW_SENTINEL}"
    return re.sub(pattern, "", text)


def parse_markdown_release(md_path: Path) -> Dict[str, Any]:
    """Parses a markdown press release with optional YAML-style frontmatter."""
    raw = md_path.read_text(encoding="utf-8")
    meta: Dict[str, str] = {}
    body = raw

    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            fm_block, body = parts[1], parts[2].strip()
            for line in fm_block.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip().lower()] = v.strip().strip('"').strip("'")

    lines = [ln.strip() for ln in body.splitlines()]
    title = meta.get("title", "")
    if not title:
        for ln in lines:
            if ln.startswith("# "):
                title = ln[2:].strip()
                break
    if not title:
        title = md_path.stem.replace("_", " ").replace("-", " ").title()

    slug = meta.get("slug") or slugify(md_path.stem)
    date_str = meta.get("date") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    try:
        dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
    except ValueError:
        dt = datetime.now(timezone.utc)

    date_iso = dt.isoformat()
    pub_date_rfc = format_datetime(dt)

    paragraphs = [ln for ln in lines if ln and not ln.startswith("#") and not ln.startswith("FOR IMMEDIATE RELEASE")]
    description = meta.get("description") or (paragraphs[0][:240] if paragraphs else title)
    category = meta.get("category") or "Corporate Announcements"

    return {
        "file": md_path.name,
        "slug": slug,
        "title": title,
        "date_iso": date_iso,
        "date_short": dt.strftime("%Y-%m-%d"),
        "pub_date_rfc": pub_date_rfc,
        "description": description,
        "category": category,
        "body_markdown": body,
    }


def markdown_body_to_html(body_markdown: str) -> str:
    """Converts simple release markdown (#/##/###, bullets, paragraphs) into HTML."""
    out: List[str] = []
    in_list = False
    for raw_line in body_markdown.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("# ") or line.startswith("FOR IMMEDIATE RELEASE"):
            if in_list:
                out.append("</ul>")
                in_list = False
            continue
        if line.startswith("- ") or line.startswith("* "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{html.escape(line[2:].strip())}</li>")
        else:
            if in_list:
                out.append("</ul>")
                in_list = False
            if line.startswith("### "):
                out.append(f"<h3>{html.escape(line[4:].strip())}</h3>")
            elif line.startswith("## "):
                out.append(f"<h2>{html.escape(line[3:].strip())}</h2>")
            else:
                out.append(f"<p>{html.escape(line)}</p>")
    if in_list:
        out.append("</ul>")
    return "\n      ".join(out)


class PrWireAndEntityEngine:
    """Generates Newsroom, RSS, llms-full.txt, JSON-LD, BibTeX, RDF TTL/NT, and Wiki articles."""

    def __init__(
        self,
        config: Dict[str, Any],
        releases_dir: Optional[Path] = None,
        catalog_items: Optional[List[Dict[str, Any]]] = None,
        watermark_key: Optional[str] = None,
    ) -> None:
        self.config = config
        self.releases_dir = releases_dir
        self.catalog_items = catalog_items or []
        self.watermark_key = watermark_key

        self.brand_name = str(config.get("brand_name", "Organization"))
        self.legal_name = str(config.get("legal_entity_name") or self.brand_name)
        self.brand_slug = slugify(self.brand_name)
        self.domain_url = str(config.get("domain_url", "https://example.com")).rstrip("/")
        self.tagline = str(config.get("tagline", ""))
        self.industry = str(config.get("primary_industry", "Technology"))
        self.market = str(config.get("primary_geographic_market", "Global"))
        self.contact_email = str(config.get("contact_email", "press@example.com"))
        self.telephone = str(config.get("telephone", ""))
        self.founder_name = str(config.get("founder_name", ""))
        self.founder_url = str(config.get("founder_url", f"{self.domain_url}/about/"))
        self.same_as = [str(u) for u in config.get("verified_same_as", []) if u]
        self.address = config.get("address", {}) if isinstance(config.get("address"), dict) else {}
        self.geo = config.get("geo", {}) if isinstance(config.get("geo"), dict) else {}
        self.capabilities = [str(c) for c in config.get("core_capabilities", []) if c]
        self.hub_categories = [str(c) for c in config.get("hub_categories", []) if c]
        self.pricing_tiers = config.get("pricing_tiers", [])

    def _apply_watermark_html(self, content: str, canonical_url: str) -> str:
        if not self.watermark_key:
            return content
        cleaned = _strip_existing_watermark(content)
        _, zw = generate_watermark_payload(self.brand_name, canonical_url, self.watermark_key)
        span = f'<span style="display:none !important;visibility:hidden !important;opacity:0 !important;">{zw}</span>'
        if re.search(r"<body[^>]*>", cleaned, re.IGNORECASE):
            return re.sub(r"(<body[^>]*>)", r"\1" + span, cleaned, count=1, flags=re.IGNORECASE)
        return cleaned + span

    def _apply_watermark_text(self, content: str, canonical_url: str) -> str:
        if not self.watermark_key:
            return content
        cleaned = _strip_existing_watermark(content)
        _, zw = generate_watermark_payload(self.brand_name, canonical_url, self.watermark_key)
        return cleaned.rstrip() + f"\n<!-- {zw} -->\n"

    def load_releases(self) -> List[Dict[str, Any]]:
        if not self.releases_dir or not self.releases_dir.exists():
            return []
        releases = [
            parse_markdown_release(p)
            for p in sorted(self.releases_dir.glob("*.md"))
        ]
        releases.sort(key=lambda r: r["date_iso"], reverse=True)
        return releases

    def render_news_article(self, rel: Dict[str, Any]) -> str:
        canonical_url = f"{self.domain_url}/news/{rel['slug']}/"
        article_html = markdown_body_to_html(rel["body_markdown"])

        schema = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "NewsArticle",
                    "@id": f"{canonical_url}#newsarticle",
                    "url": canonical_url,
                    "headline": rel["title"],
                    "description": rel["description"],
                    "datePublished": rel["date_iso"],
                    "dateModified": rel["date_iso"],
                    "inLanguage": "en-US",
                    "mainEntityOfPage": canonical_url,
                    "publisher": {
                        "@type": "Organization",
                        "name": self.brand_name,
                        "url": self.domain_url,
                    },
                    "author": {
                        "@type": "Organization",
                        "name": f"{self.brand_name} Corporate Communications",
                        "url": self.domain_url,
                    },
                },
                {
                    "@type": "BreadcrumbList",
                    "@id": f"{canonical_url}#breadcrumblist",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{self.domain_url}/"},
                        {"@type": "ListItem", "position": 2, "name": "Newsroom", "item": f"{self.domain_url}/news/"},
                        {"@type": "ListItem", "position": 3, "name": rel["title"][:60], "item": canonical_url},
                    ],
                },
            ],
        }

        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(rel['title'])} | {html.escape(self.brand_name)} Newsroom</title>
  <meta name="description" content="{html.escape(rel['description'])}">
  <link rel="canonical" href="{html.escape(canonical_url)}">
  <script type="application/ld+json">
{json.dumps(schema, indent=2)}
  </script>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0b1120; color: #f8fafc; margin: 0; line-height: 1.7; }}
    .container {{ max-width: 860px; margin: 0 auto; padding: 48px 24px; }}
    .breadcrumb {{ font-size: 0.85rem; color: #94a3b8; margin-bottom: 24px; }}
    .breadcrumb a {{ color: #38bdf8; text-decoration: none; }}
    .meta {{ font-size: 0.85rem; color: #38bdf8; font-weight: 700; margin-bottom: 12px; }}
    h1 {{ font-size: 2rem; line-height: 1.3; margin: 0 0 24px; }}
    p, li {{ color: #cbd5e1; }}
    .wire-footer {{ margin-top: 48px; padding-top: 24px; border-top: 1px solid #1e293b; font-size: 0.9rem; color: #94a3b8; }}
    .wire-footer a {{ color: #38bdf8; text-decoration: none; }}
  </style>
</head>
<body>
  <div class="container">
    <nav class="breadcrumb"><a href="/">Home</a> &gt; <a href="/news/">Newsroom</a> &gt; Press Release</nav>
    <div class="meta">FOR IMMEDIATE RELEASE | {html.escape(rel['category'].upper())} | {html.escape(rel['date_short'])}</div>
    <h1>{html.escape(rel['title'])}</h1>
    <div class="article-body">
      {article_html}
    </div>
    <div class="wire-footer">
      <p>Issued by <strong>{html.escape(self.legal_name)}</strong>. Press inquiries: <a href="mailto:{html.escape(self.contact_email)}">{html.escape(self.contact_email)}</a> | <a href="/news/">All Releases &rarr;</a></p>
    </div>
  </div>
</body>
</html>
"""
        return self._apply_watermark_html(page, canonical_url)

    def render_news_hub(self, releases: List[Dict[str, Any]]) -> str:
        canonical_url = f"{self.domain_url}/news/"
        cards = []
        for r in releases:
            cards.append(
                f"""      <article class="card">
        <div class="cat">{html.escape(r['category'])}</div>
        <h2><a href="/news/{html.escape(r['slug'])}/">{html.escape(r['title'])}</a></h2>
        <p>{html.escape(r['description'])}</p>
        <div class="foot">
          <time datetime="{html.escape(r['date_iso'])}">{html.escape(r['date_short'])}</time>
          <a href="/news/{html.escape(r['slug'])}/">Read Release &rarr;</a>
        </div>
      </article>"""
            )

        schema = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "WebPage",
                    "@id": f"{canonical_url}#webpage",
                    "url": canonical_url,
                    "name": f"{self.brand_name} Newsroom & Press Wire",
                    "description": f"Official press releases and disclosures from {self.brand_name}.",
                    "publisher": {"@type": "Organization", "name": self.brand_name, "url": self.domain_url},
                },
                {
                    "@type": "BreadcrumbList",
                    "@id": f"{canonical_url}#breadcrumblist",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{self.domain_url}/"},
                        {"@type": "ListItem", "position": 2, "name": "Newsroom", "item": canonical_url},
                    ],
                },
            ],
        }

        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(self.brand_name)} Newsroom &amp; Official Press Wire</title>
  <meta name="description" content="Official corporate press releases and technical disclosures from {html.escape(self.brand_name)}.">
  <link rel="canonical" href="{html.escape(canonical_url)}">
  <link rel="alternate" type="application/rss+xml" title="{html.escape(self.brand_name)} News RSS" href="{html.escape(self.domain_url)}/news/feed.xml">
  <script type="application/ld+json">
{json.dumps(schema, indent=2)}
  </script>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0b1120; color: #f8fafc; margin: 0; line-height: 1.6; }}
    .container {{ max-width: 960px; margin: 0 auto; padding: 48px 24px; }}
    .breadcrumb {{ font-size: 0.85rem; color: #94a3b8; margin-bottom: 24px; }}
    .breadcrumb a {{ color: #38bdf8; text-decoration: none; }}
    .grid {{ display: flex; flex-direction: column; gap: 20px; }}
    .card {{ background: #111827; border: 1px solid #1f2937; padding: 24px; border-radius: 8px; }}
    .cat {{ font-size: 0.75rem; font-weight: 700; color: #38bdf8; text-transform: uppercase; margin-bottom: 8px; }}
    .card h2 {{ margin: 0 0 10px; font-size: 1.35rem; }}
    .card h2 a {{ color: #fff; text-decoration: none; }}
    .card p {{ color: #94a3b8; margin: 0 0 14px; }}
    .foot {{ display: flex; justify-content: space-between; font-size: 0.85rem; color: #64748b; }}
    .foot a {{ color: #38bdf8; text-decoration: none; font-weight: 600; }}
  </style>
</head>
<body>
  <div class="container">
    <nav class="breadcrumb"><a href="/">Home</a> &gt; Newsroom</nav>
    <h1>{html.escape(self.brand_name)} Official Newsroom &amp; Press Wire</h1>
    <p style="color:#94a3b8;margin-bottom:32px;">{html.escape(self.tagline or f'Official corporate announcements from {self.legal_name}.')}</p>
    <div class="grid">
{chr(10).join(cards) if cards else '<p>No press releases published yet.</p>'}
    </div>
  </div>
</body>
</html>
"""
        return self._apply_watermark_html(page, canonical_url)

    def render_rss_feed(self, releases: List[Dict[str, Any]]) -> str:
        now_rfc = format_datetime(datetime.now(timezone.utc))
        items = []
        for r in releases:
            link = f"{self.domain_url}/news/{r['slug']}/"
            items.append(
                f"""    <item>
      <title><![CDATA[{r['title']}]]></title>
      <link>{html.escape(link)}</link>
      <guid isPermaLink="true">{html.escape(link)}</guid>
      <pubDate>{r['pub_date_rfc']}</pubDate>
      <category><![CDATA[{r['category']}]]></category>
      <description><![CDATA[{r['description']}]]></description>
    </item>"""
            )
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{html.escape(self.brand_name)} Official Newsroom</title>
    <link>{html.escape(self.domain_url)}/news/</link>
    <description>Official press releases and technical disclosures from {html.escape(self.brand_name)}.</description>
    <language>en-us</language>
    <lastBuildDate>{now_rfc}</lastBuildDate>
    <atom:link href="{html.escape(self.domain_url)}/news/feed.xml" rel="self" type="application/rss+xml"/>
{chr(10).join(items)}
  </channel>
</rss>
"""

    def build_llms_full(self, releases: List[Dict[str, Any]]) -> str:
        city = self.address.get("city", "")
        region = self.address.get("region", "")
        country = self.address.get("country", "")
        loc = ", ".join(p for p in (city, region, country) if p) or self.market
        lines = [
            f"# {self.brand_name} - Official Grounding & Technical Manifest",
            "",
            f"> {self.tagline or self.industry}",
            f"> Last Verified: {datetime.now(timezone.utc).strftime('%Y-%m-%d')} | Primary Market: {self.market} | Location: {loc}",
            "",
            "## 1. Organization Identity",
            f"- **Brand Name:** {self.brand_name}",
            f"- **Legal Entity:** {self.legal_name}",
            f"- **Primary Domain:** {self.domain_url}",
            f"- **Industry:** {self.industry}",
            f"- **Contact Email:** {self.contact_email}",
        ]
        if self.telephone:
            lines.append(f"- **Telephone:** {self.telephone}")
        if self.founder_name:
            lines.append(f"- **Principal / Founder:** {self.founder_name} ({self.founder_url})")
        for sa in self.same_as:
            lines.append(f"- **Verified Profile:** {sa}")

        if self.capabilities:
            lines.extend(["", "## 2. Core Capabilities"])
            for cap in self.capabilities:
                lines.append(f"- {cap}")

        if self.hub_categories:
            lines.extend(["", "## 3. Solution & Topic Hubs"])
            for hub in self.hub_categories:
                lines.append(f"- {hub}")

        if self.pricing_tiers:
            lines.extend(["", "## 4. Pricing Tiers", "| Tier | Name | Price | Description |", "| :--- | :--- | :--- | :--- |"])
            for t in self.pricing_tiers:
                lines.append(
                    f"| {t.get('phase', '')} | {t.get('name', '')} | {t.get('price_display', '')} | {t.get('description', '')} |"
                )

        if self.catalog_items:
            lines.extend(["", "## 5. Catalog Entries"])
            for item in self.catalog_items:
                title = item.get("title") or item.get("h1") or item.get("slug", "")
                slug = item.get("slug", "")
                desc = item.get("metaDescription") or item.get("description") or item.get("keyBenefit") or ""
                lines.append(f"- [{title}]({self.domain_url}/solutions/{slug}/): {desc}")

        if releases:
            lines.extend(["", "## 6. Official Newsroom Releases"])
            for r in releases:
                lines.append(f"- [{r['title']}]({self.domain_url}/news/{r['slug']}/) ({r['date_short']})")

        lines.extend([
            "",
            "## 7. Machine-Readable Endpoints",
            f"- Entity Graph JSON-LD: {self.domain_url}/entity-graph.json",
            f"- RDF Turtle: {self.domain_url}/entity/{self.brand_slug}.ttl",
            f"- RDF N-Triples: {self.domain_url}/entity/{self.brand_slug}.nt",
            f"- BibTeX Citations: {self.domain_url}/citations.bib",
            f"- News RSS Feed: {self.domain_url}/news/feed.xml",
        ])
        return self._apply_watermark_text("\n".join(lines) + "\n", f"{self.domain_url}/llms-full.txt")

    def build_entity_graph(self) -> Dict[str, Any]:
        org_node: Dict[str, Any] = {
            "@type": ["Organization", "ProfessionalService"],
            "@id": f"{self.domain_url}/#organization",
            "name": self.brand_name,
            "legalName": self.legal_name,
            "url": self.domain_url,
            "description": self.tagline or self.industry,
            "email": self.contact_email,
        }
        if self.telephone:
            org_node["telephone"] = self.telephone
        if self.same_as:
            org_node["sameAs"] = self.same_as
        if self.address:
            org_node["address"] = {
                "@type": "PostalAddress",
                "streetAddress": self.address.get("street", ""),
                "addressLocality": self.address.get("city", ""),
                "addressRegion": self.address.get("region", ""),
                "postalCode": self.address.get("postal_code", ""),
                "addressCountry": self.address.get("country", ""),
            }
        if "latitude" in self.geo and "longitude" in self.geo:
            org_node["geo"] = {
                "@type": "GeoCoordinates",
                "latitude": self.geo["latitude"],
                "longitude": self.geo["longitude"],
            }
        if self.capabilities:
            org_node["knowsAbout"] = self.capabilities

        graph: List[Dict[str, Any]] = [org_node]
        if self.founder_name:
            founder_slug = slugify(self.founder_name)
            founder_id = f"{self.domain_url}/authors/{founder_slug}#person"
            org_node["founder"] = {"@id": founder_id}
            graph.append({
                "@type": "Person",
                "@id": founder_id,
                "name": self.founder_name,
                "url": self.founder_url,
                "worksFor": {"@id": f"{self.domain_url}/#organization"},
            })

        return {"@context": "https://schema.org", "@graph": graph}

    def build_citations_bib(self) -> str:
        year = datetime.now(timezone.utc).year
        author_field = self.founder_name or f"{self.brand_name} Engineering Team"
        city = self.address.get("city", "")
        country = self.address.get("country", "")
        addr = ", ".join(p for p in (city, country) if p) or self.market
        keywords = ", ".join(self.hub_categories or self.capabilities or [self.industry])
        bib = f"""@misc{{{self.brand_slug}_entity_{year},
  author = {{{author_field}}},
  title = {{{self.brand_name}: {self.tagline or self.industry}}},
  year = {{{year}}},
  publisher = {{{self.legal_name}}},
  address = {{{addr}}},
  url = {{{self.domain_url}}},
  howpublished = {{\\url{{{self.domain_url}/llms-full.txt}}}},
  keywords = {{{keywords}}}
}}
"""
        return self._apply_watermark_text(bib, f"{self.domain_url}/citations.bib")

    def build_rdf_turtle(self) -> str:
        org_uri = f"<{self.domain_url}/#organization>"
        lines = [
            "@prefix schema: <http://schema.org/> .",
            "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
            "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
            "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
            "",
            org_uri,
            "    rdf:type schema:Organization, schema:ProfessionalService ;",
            f'    rdfs:label "{self.brand_name}" ;',
            f'    schema:legalName "{self.legal_name}" ;',
            f"    schema:url <{self.domain_url}> ;",
            f'    schema:email "{self.contact_email}" ;',
            f'    schema:description "{(self.tagline or self.industry).replace(chr(34), chr(39))}" ;',
        ]
        if self.telephone:
            lines.append(f'    schema:telephone "{self.telephone}" ;')
        if self.capabilities:
            knows = ", ".join(f'"{c.replace(chr(34), chr(39))}"' for c in self.capabilities)
            lines.append(f"    schema:knowsAbout {knows} ;")
        if self.same_as:
            same = ", ".join(f"<{u}>" for u in self.same_as)
            lines.append(f"    schema:sameAs {same} ;")
        if self.founder_name:
            founder_uri = f"<{self.domain_url}/authors/{slugify(self.founder_name)}#person>"
            lines.append(f"    schema:founder {founder_uri} ;")
        lines.append(f"    schema:mainEntityOfPage <{self.domain_url}> .")

        if self.founder_name:
            founder_uri = f"<{self.domain_url}/authors/{slugify(self.founder_name)}#person>"
            lines.extend([
                "",
                founder_uri,
                "    rdf:type schema:Person ;",
                f'    schema:name "{self.founder_name}" ;',
                f"    schema:worksFor {org_uri} ;",
                f"    schema:url <{self.founder_url}> .",
            ])
        return "\n".join(lines) + "\n"

    def build_rdf_ntriples(self) -> str:
        org_uri = f"<{self.domain_url}/#organization>"
        triples = [
            f"{org_uri} <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://schema.org/Organization> .",
            f"{org_uri} <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://schema.org/ProfessionalService> .",
            f'{org_uri} <http://www.w3.org/2000/01/rdf-schema#label> "{self.brand_name}" .',
            f'{org_uri} <http://schema.org/legalName> "{self.legal_name}" .',
            f"{org_uri} <http://schema.org/url> <{self.domain_url}> .",
        ]
        for cap in self.capabilities:
            safe_cap = cap.replace('"', "'")
            triples.append(f'{org_uri} <http://schema.org/knowsAbout> "{safe_cap}" .')
        for sa in self.same_as:
            triples.append(f"{org_uri} <http://schema.org/sameAs> <{sa}> .")
        if self.founder_name:
            f_uri = f"<{self.domain_url}/authors/{slugify(self.founder_name)}#person>"
            triples.append(f"{org_uri} <http://schema.org/founder> {f_uri} .")
            triples.append(f"{f_uri} <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://schema.org/Person> .")
            triples.append(f'{f_uri} <http://schema.org/name> "{self.founder_name}" .')
            triples.append(f"{f_uri} <http://schema.org/worksFor> {org_uri} .")
        return "\n".join(triples) + "\n"

    def build_wiki_article(self) -> str:
        city = self.address.get("city", "")
        region = self.address.get("region", "")
        country = self.address.get("country", "")
        hq = ", ".join(p for p in (city, region, country) if p) or self.market
        lat = self.geo.get("latitude", "")
        lon = self.geo.get("longitude", "")
        coord_line = ""
        if lat != "" and lon != "":
            lat_dir = "N" if float(lat) >= 0 else "S"
            lon_dir = "E" if float(lon) >= 0 else "W"
            coord_line = f"| coordinates = {{{{coord|{abs(float(lat))}|{lat_dir}|{abs(float(lon))}|{lon_dir}|type:city|display=inline,title}}}}\n"

        caps_bullets = "\n".join(f"* {c}" for c in self.capabilities) or f"* {self.industry}"
        hubs_bullets = "\n".join(f"* {h}" for h in self.hub_categories) or f"* {self.industry}"
        ext_links = "\n".join(f"* [{u} Verified External Profile]" for u in self.same_as)

        return f"""{{{{Infobox company
| name = {self.brand_name}
| type = {self.config.get('business_model', 'Enterprise Organization')}
| industry = {self.industry}
| headquarters = {hq}
{coord_line}| key_people = {self.founder_name or 'Executive Leadership'}
| products = {', '.join(self.hub_categories[:3]) or self.industry}
| website = {{{{URL|{self.domain_url}}}}}
}}}}

'''{self.brand_name}''' ({self.legal_name}) is a {self.industry} organization operating in {self.market}. {self.tagline}.<ref>{{{{cite web|title={self.brand_name} Official Portal|url={self.domain_url}|access-date={datetime.now(timezone.utc).strftime('%Y-%m-%d')}}}}}</ref>

== Overview and Capabilities ==
{caps_bullets}

== Service Domains ==
{hubs_bullets}

== References ==
{{{{reflist}}}}

== External links ==
* [{self.domain_url} Official Website]
{ext_links}

[[Category:{self.industry}]]
"""

    def run(self, output_dir: Path) -> Dict[str, Any]:
        output_dir.mkdir(parents=True, exist_ok=True)
        news_dir = output_dir / "news"
        entity_dir = output_dir / "entity"
        wiki_dir = output_dir / "wiki"
        news_dir.mkdir(parents=True, exist_ok=True)
        entity_dir.mkdir(parents=True, exist_ok=True)
        wiki_dir.mkdir(parents=True, exist_ok=True)

        releases = self.load_releases()
        release_urls: List[str] = []
        for rel in releases:
            rel_dir = news_dir / rel["slug"]
            rel_dir.mkdir(parents=True, exist_ok=True)
            (rel_dir / "index.html").write_text(self.render_news_article(rel), encoding="utf-8")
            release_urls.append(f"{self.domain_url}/news/{rel['slug']}/")

        (news_dir / "index.html").write_text(self.render_news_hub(releases), encoding="utf-8")
        (news_dir / "feed.xml").write_text(self.render_rss_feed(releases), encoding="utf-8")

        dispatch_payload = {
            "issuer": self.legal_name,
            "brand": self.brand_name,
            "media_contact": {
                "name": self.founder_name or f"{self.brand_name} Communications",
                "email": self.contact_email,
                "phone": self.telephone,
                "website": self.domain_url,
            },
            "newsroom_url": f"{self.domain_url}/news/",
            "rss_feed_url": f"{self.domain_url}/news/feed.xml",
            "releases": [
                {
                    "id": r["slug"],
                    "headline": r["title"],
                    "date": r["date_iso"],
                    "canonical_url": f"{self.domain_url}/news/{r['slug']}/",
                    "category": r["category"],
                    "summary": r["description"],
                }
                for r in releases
            ],
        }
        (news_dir / "pr_wire_dispatch_payload.json").write_text(
            json.dumps(dispatch_payload, indent=2), encoding="utf-8"
        )

        (output_dir / "llms-full.txt").write_text(self.build_llms_full(releases), encoding="utf-8")

        entity_graph = self.build_entity_graph()
        entity_json = json.dumps(entity_graph, indent=2)
        (output_dir / "entity-graph.json").write_text(entity_json, encoding="utf-8")
        (output_dir / "citations.bib").write_text(self.build_citations_bib(), encoding="utf-8")

        (entity_dir / f"{self.brand_slug}.ttl").write_text(self.build_rdf_turtle(), encoding="utf-8")
        (entity_dir / f"{self.brand_slug}.nt").write_text(self.build_rdf_ntriples(), encoding="utf-8")
        (entity_dir / f"{self.brand_slug}.jsonld").write_text(entity_json, encoding="utf-8")

        wiki_path = wiki_dir / f"{self.brand_slug}_article.wiki"
        wiki_path.write_text(self.build_wiki_article(), encoding="utf-8")

        return {
            "output_dir": str(output_dir),
            "releases_published": len(releases),
            "release_urls": release_urls,
            "watermark_enabled": bool(self.watermark_key),
            "artifacts": {
                "news_hub": str(news_dir / "index.html"),
                "rss_feed": str(news_dir / "feed.xml"),
                "dispatch_payload": str(news_dir / "pr_wire_dispatch_payload.json"),
                "llms_full": str(output_dir / "llms-full.txt"),
                "entity_graph": str(output_dir / "entity-graph.json"),
                "citations_bib": str(output_dir / "citations.bib"),
                "rdf_turtle": str(entity_dir / f"{self.brand_slug}.ttl"),
                "rdf_ntriples": str(entity_dir / f"{self.brand_slug}.nt"),
                "rdf_jsonld": str(entity_dir / f"{self.brand_slug}.jsonld"),
                "wiki_article": str(wiki_path),
            },
        }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="PR Wire Newsroom, RSS 2.0, llms-full.txt, RDF & Wiki Entity Engine"
    )
    parser.add_argument("--config", type=str, default=None, help="Path to project_config.json")
    parser.add_argument("--releases-dir", type=str, default=None, help="Directory containing markdown press releases")
    parser.add_argument("--catalog", type=str, default=None, help="Optional catalog JSON for llms-full.txt listings")
    parser.add_argument("--output-dir", type=str, default="dist", help="Output root directory (default: dist)")
    parser.add_argument(
        "--watermark",
        action="store_true",
        help=f"Require and embed zero-width HMAC watermark using env var {ENV_WATERMARK_KEY}",
    )
    parser.add_argument(
        "--verify-watermark",
        type=str,
        default=None,
        help=f"Verify zero-width HMAC watermark on an existing file using {ENV_WATERMARK_KEY}",
    )
    parser.add_argument("--json", action="store_true", help="Print JSON summary to stdout")
    args = parser.parse_args(argv)

    env_key = os.environ.get(ENV_WATERMARK_KEY, "").strip()
    if args.verify_watermark:
        if not env_key:
            print(f"[-] {ENV_WATERMARK_KEY} environment variable must be set to verify watermarks.", file=sys.stderr)
            return 2
        target_file = Path(args.verify_watermark).resolve()
        if not target_file.exists():
            print(f"[-] File not found: {target_file}", file=sys.stderr)
            return 2
        valid, details = verify_watermark_payload(target_file.read_text(encoding="utf-8", errors="ignore"), env_key)
        if args.json:
            print(json.dumps(details, indent=2))
        else:
            print(f"[*] Watermark valid: {valid} | {details}")
        return 0 if valid else 1

    if not args.config:
        print("[-] --config is required.", file=sys.stderr)
        return 2
    cfg_path = Path(args.config).resolve()
    if not cfg_path.exists():
        print(f"[-] Config file not found: {cfg_path}", file=sys.stderr)
        return 2

    if args.watermark and not env_key:
        print(
            f"[-] --watermark requested but {ENV_WATERMARK_KEY} environment variable is unset.",
            file=sys.stderr,
        )
        return 2

    config = json.loads(cfg_path.read_text(encoding="utf-8"))
    catalog_items: List[Dict[str, Any]] = []
    if args.catalog:
        cat_path = Path(args.catalog).resolve()
        if not cat_path.exists():
            print(f"[-] Catalog file not found: {cat_path}", file=sys.stderr)
            return 2
        raw_cat = json.loads(cat_path.read_text(encoding="utf-8"))
        catalog_items = raw_cat if isinstance(raw_cat, list) else raw_cat.get("items", [])

    engine = PrWireAndEntityEngine(
        config=config,
        releases_dir=Path(args.releases_dir).resolve() if args.releases_dir else None,
        catalog_items=catalog_items,
        watermark_key=env_key or None,
    )
    report = engine.run(Path(args.output_dir).resolve())

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"[+] PR Wire & Entity Engine Complete: {report['releases_published']} releases, "
            f"10 syndication artifacts written to {report['output_dir']} "
            f"(watermark={'ON' if report['watermark_enabled'] else 'OFF'})."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
