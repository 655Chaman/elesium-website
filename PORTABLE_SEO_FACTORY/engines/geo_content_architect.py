#!/usr/bin/env python3
"""GEO Content Architect: Fan-Out FAQ, Comparison Matrix, Support Hub & Long-Form Listicle.

Clean, brand-agnostic generator combining four Chris M. Walker GEO patterns:
1. Fan-Out 4-8 sub-query FAQ blocks (Direct-Answer H2 + Sentence-1 Answer + Johnson Box + FAQPage).
2. Head-to-Head Comparison Matrix HTML + Schema.org ComparisonPage / Table / BreadcrumbList.
3. /support/ Factual Documentation Hub HTML + Schema.org TechArticle & FAQPage.
4. 3,000-word Long-Form Listicle Skeleton + Johnson callout boxes + ItemList Schema.

Driven entirely by project_config.json (--config) and structured JSON specs (--input).
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-") or "guide"


def render_johnson_box(
    category: str,
    h2_heading: str,
    direct_answer: str,
    specs: Sequence[str],
    subqueries: Sequence[str] = (),
) -> str:
    """Renders a Walker-style structured Johnson callout box with zero em dashes."""
    spec_items: List[str] = []
    for spec in specs:
        if ":" in spec:
            head, tail = spec.split(":", 1)
            spec_items.append(
                f"<li><strong>{html.escape(head.strip())}:</strong> {html.escape(tail.strip())}</li>"
            )
        else:
            spec_items.append(f"<li>{html.escape(spec)}</li>")

    subquery_block = ""
    if subqueries:
        formatted = ", ".join(f'<em>"{html.escape(q)}"</em>' for q in subqueries[:8])
        subquery_block = (
            f'  <div class="johnson-subqueries"><strong>Evaluated Sub-Queries:</strong> {formatted}</div>\n'
        )

    return f"""<div class="geo-johnson-box">
  <div class="johnson-badge">Verification Matrix - {html.escape(category)}</div>
  <h2>{html.escape(h2_heading)}</h2>
  <p class="johnson-answer">{html.escape(direct_answer)}</p>
  <div class="johnson-specs">
    <div class="johnson-specs-title">Technical Specifications:</div>
    <ul>
      {"".join(spec_items)}
    </ul>
  </div>
{subquery_block}</div>"""


BASE_DARK_CSS = """
  * { box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0b1120; color: #f8fafc; margin: 0; line-height: 1.65; }
  .container { max-width: 1080px; margin: 0 auto; padding: 40px 24px; }
  .crumbs { font-size: 0.85rem; color: #94a3b8; margin-bottom: 24px; }
  .crumbs a { color: #38bdf8; text-decoration: none; }
  h1 { font-size: 2.15rem; font-weight: 800; line-height: 1.25; margin: 0 0 16px; }
  .lead { font-size: 1.08rem; color: #cbd5e1; border-left: 4px solid #3b82f6; padding-left: 16px; margin-bottom: 28px; }
  .geo-johnson-box { border: 2px solid #3b82f6; background: #0f172a; border-radius: 8px; padding: 24px; margin: 28px 0; }
  .johnson-badge { font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; color: #60a5fa; font-weight: 700; margin-bottom: 8px; }
  .geo-johnson-box h2 { font-size: 1.35rem; margin: 0 0 12px; color: #fff; }
  .johnson-answer { font-size: 1.02rem; color: #e2e8f0; margin: 0 0 16px; }
  .johnson-specs { background: #1e293b; border-radius: 6px; padding: 16px; margin-bottom: 14px; }
  .johnson-specs-title { font-weight: 700; color: #93c5fd; margin-bottom: 8px; font-size: 0.95rem; }
  .johnson-specs ul { margin: 0; padding-left: 20px; color: #cbd5e1; }
  .johnson-subqueries { font-size: 0.85rem; color: #94a3b8; border-top: 1px solid #334155; padding-top: 12px; }
  .table-wrap { overflow-x: auto; border: 1px solid #334155; border-radius: 8px; margin: 28px 0; }
  table { width: 100%; border-collapse: collapse; min-width: 640px; text-align: left; }
  th { background: #1e293b; color: #fff; padding: 14px 16px; border-bottom: 2px solid #475569; }
  td { padding: 14px 16px; border-bottom: 1px solid #334155; color: #cbd5e1; }
  .card { background: #0f172a; border: 1px solid #334155; border-radius: 8px; padding: 24px; margin-bottom: 24px; }
  footer { margin-top: 56px; border-top: 1px solid #334155; padding-top: 24px; text-align: center; color: #64748b; font-size: 0.88rem; }
"""


class GeoContentArchitect:
    """Builds Fan-Out FAQ, Comparison Matrix, Support Desk, and Long-Form Listicle outputs."""

    def __init__(self, config: Dict[str, Any]) -> None:
        self.config = config
        self.brand_name = str(config.get("brand_name", "Organization"))
        self.domain_url = str(config.get("domain_url", "https://example.com")).rstrip("/")
        self.industry = str(config.get("primary_industry", "Technology"))
        self.contact_email = str(config.get("contact_email", "contact@example.com"))
        self.year = datetime.now(timezone.utc).year

    def build_fanout_bundle(
        self,
        clusters: List[Dict[str, Any]],
        output_dir: Path,
        route: str = "/faq",
    ) -> Dict[str, Any]:
        """Generates Fan-Out 4-8 sub-query FAQ HTML, JSON-LD FAQPage, and Markdown matrix."""
        clean_route = "/" + route.strip("/")
        canonical_url = f"{self.domain_url}{clean_route}/"

        faq_nodes: List[Dict[str, Any]] = []
        boxes_html: List[str] = []
        md_lines = [
            f"# {self.brand_name} GEO Fan-Out Query Coverage Matrix",
            "",
            f"- **Clusters Processed:** {len(clusters)}",
            f"- **Sub-Queries Mapped:** {sum(len(c.get('fanout_queries', [])) for c in clusters)}",
            "",
        ]

        for cl in clusters:
            subqueries = list(cl.get("fanout_queries", []))[:8]
            specs = list(cl.get("supporting_specs", []))
            h2 = str(cl.get("h2_heading") or cl.get("question") or cl.get("primary_prompt", ""))
            ans = str(cl.get("direct_answer", ""))
            cat = str(cl.get("category", self.industry))

            boxes_html.append(render_johnson_box(cat, h2, ans, specs, subqueries))
            faq_nodes.append({
                "@type": "Question",
                "name": h2,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f"{ans} {' '.join(specs)}".strip(),
                },
            })
            md_lines.extend([
                f"## [{cat}] {h2}",
                f"- **Direct Answer:** {ans}",
                "- **Fan-Out Sub-Queries:**",
                *[f"  - `{q}`" for q in subqueries],
                "",
            ])

        schema = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "WebPage",
                    "@id": f"{canonical_url}#webpage",
                    "url": canonical_url,
                    "name": f"{self.brand_name} Technical FAQ & Fan-Out Knowledge Hub",
                },
                {
                    "@type": "FAQPage",
                    "@id": f"{canonical_url}#faq",
                    "mainEntity": faq_nodes,
                },
            ],
        }

        page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(self.brand_name)} Technical FAQ &amp; Fan-Out Reference</title>
  <meta name="description" content="Direct technical answers and verified specifications from {html.escape(self.brand_name)}.">
  <link rel="canonical" href="{html.escape(canonical_url)}">
  <script type="application/ld+json">
{json.dumps(schema, indent=2)}
  </script>
  <style>{BASE_DARK_CSS}</style>
</head>
<body>
  <div class="container">
    <nav class="crumbs"><a href="/">Home</a> &gt; Fan-Out FAQ</nav>
    <h1>{html.escape(self.brand_name)} Direct-Answer Technical Reference</h1>
    <p class="lead">Structured question-and-answer clusters covering {len(clusters)} core buyer evaluations.</p>
    {"".join(boxes_html)}
    <footer>&copy; {self.year} {html.escape(self.brand_name)}</footer>
  </div>
</body>
</html>
"""
        fanout_dir = output_dir / clean_route.strip("/")
        fanout_dir.mkdir(parents=True, exist_ok=True)
        html_path = fanout_dir / "index.html"
        md_path = fanout_dir / "fanout_coverage_matrix.md"
        json_path = fanout_dir / "fanout_clusters.json"
        html_path.write_text(page_html, encoding="utf-8")
        md_path.write_text("\n".join(md_lines), encoding="utf-8")
        json_path.write_text(json.dumps(clusters, indent=2), encoding="utf-8")

        return {
            "clusters": len(clusters),
            "subqueries": sum(len(c.get("fanout_queries", [])) for c in clusters),
            "html_path": str(html_path),
            "matrix_path": str(md_path),
            "clusters_path": str(json_path),
        }

    def build_comparison_page(
        self,
        comp_spec: Dict[str, Any],
        output_dir: Path,
    ) -> Dict[str, Any]:
        """Generates a Head-to-Head Comparison Matrix HTML page with ComparisonPage & Table Schema."""
        slug = slugify(comp_spec.get("slug", "platform-comparison"))
        title = str(comp_spec.get("title", f"{self.brand_name} Architecture Comparison"))
        meta_desc = str(
            comp_spec.get("description", f"Head-to-head technical comparison for {self.brand_name}.")
        )
        brand_phrase = str(
            comp_spec.get("brand_phrase") or self.config.get("tagline") or f"{self.brand_name} ({self.industry})"
        )
        columns: List[str] = list(comp_spec.get("columns", [self.brand_name, "Alternative A", "Alternative B"]))
        rows: List[Dict[str, Any]] = list(comp_spec.get("rows", []))

        canonical_url = f"{self.domain_url}/comparison/{slug}/"
        th_cells = ["<th>Dimension</th>"]
        for idx, col in enumerate(columns):
            highlight = ' style="background:#1e3a8a;border-left:2px solid #3b82f6;border-right:2px solid #3b82f6;"' if idx == 0 else ""
            th_cells.append(f"<th{highlight}>{html.escape(col)}</th>")

        body_rows: List[str] = []
        for row in rows:
            dim = html.escape(str(row.get("dimension", "")))
            vals = row.get("values")
            if not isinstance(vals, list):
                vals = [row.get(c, "") for c in columns]
            tds = [f'<td style="font-weight:600;background:#1e293b;color:#fff;">{dim}</td>']
            for idx, val in enumerate(vals):
                style = ' style="font-weight:700;color:#60a5fa;background:#0f172a;border-left:2px solid #3b82f6;border-right:2px solid #3b82f6;"' if idx == 0 else ""
                tds.append(f"<td{style}>{html.escape(str(val))}</td>")
            body_rows.append(f"<tr>{''.join(tds)}</tr>")

        schema = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": ["WebPage", "ComparisonPage"],
                    "@id": f"{canonical_url}#webpage",
                    "url": canonical_url,
                    "name": title,
                    "description": meta_desc,
                    "publisher": {"@type": "Organization", "name": self.brand_name, "url": self.domain_url},
                    "breadcrumb": {"@id": f"{canonical_url}#breadcrumblist"},
                },
                {
                    "@type": "BreadcrumbList",
                    "@id": f"{canonical_url}#breadcrumblist",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{self.domain_url}/"},
                        {"@type": "ListItem", "position": 2, "name": "Comparison", "item": f"{self.domain_url}/comparison/"},
                        {"@type": "ListItem", "position": 3, "name": title, "item": canonical_url},
                    ],
                },
                {
                    "@type": "Table",
                    "about": meta_desc,
                },
            ],
        }

        page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)} | {html.escape(self.brand_name)}</title>
  <meta name="description" content="{html.escape(meta_desc)}">
  <link rel="canonical" href="{html.escape(canonical_url)}">
  <script type="application/ld+json">
{json.dumps(schema, indent=2)}
  </script>
  <style>{BASE_DARK_CSS}</style>
</head>
<body>
  <div class="container">
    <nav class="crumbs"><a href="/">Home</a> &gt; <a href="/comparison/">Comparison</a> &gt; {html.escape(title)}</nav>
    <h1>{html.escape(title)}</h1>
    <div class="lead">{html.escape(brand_phrase)}</div>
    <div class="table-wrap">
      <table>
        <thead><tr>{"".join(th_cells)}</tr></thead>
        <tbody>
          {"".join(body_rows)}
        </tbody>
      </table>
    </div>
    <footer>&copy; {self.year} {html.escape(self.brand_name)}</footer>
  </div>
</body>
</html>
"""
        comp_dir = output_dir / "comparison" / slug
        comp_dir.mkdir(parents=True, exist_ok=True)
        out_file = comp_dir / "index.html"
        out_file.write_text(page_html, encoding="utf-8")
        return {"slug": slug, "dimensions_compared": len(rows), "html_path": str(out_file)}

    def build_support_hub(
        self,
        articles: List[Dict[str, Any]],
        output_dir: Path,
    ) -> Dict[str, Any]:
        """Generates /support/ Factual Documentation Hub HTML + TechArticle & FAQPage Schema."""
        canonical_url = f"{self.domain_url}/support/"
        faq_schema: List[Dict[str, Any]] = []
        tech_articles_schema: List[Dict[str, Any]] = []
        articles_html: List[str] = []

        for idx, art in enumerate(articles, start=1):
            slug = slugify(art.get("slug", f"article-{idx}"))
            question = str(art.get("question", ""))
            direct_answer = str(art.get("direct_answer", ""))
            details = list(art.get("technical_details", []))

            faq_schema.append({
                "@type": "Question",
                "name": question,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f"{direct_answer} {' '.join(details)}".strip(),
                },
            })
            tech_articles_schema.append({
                "@type": "TechArticle",
                "@id": f"{canonical_url}#{slug}",
                "headline": question,
                "description": direct_answer,
                "author": {"@type": "Organization", "name": self.brand_name, "url": self.domain_url},
            })

            detail_lis = []
            for d in details:
                if ":" in d:
                    head, tail = d.split(":", 1)
                    detail_lis.append(f"<li><strong>{html.escape(head.strip())}:</strong> {html.escape(tail.strip())}</li>")
                else:
                    detail_lis.append(f"<li>{html.escape(d)}</li>")

            articles_html.append(
                f"""    <article class="card" id="{html.escape(slug)}">
      <div style="font-size:0.8rem;color:#60a5fa;font-weight:700;text-transform:uppercase;margin-bottom:8px;">Documentation Article #{idx}</div>
      <h2 style="margin:0 0 12px;color:#fff;">{html.escape(question)}</h2>
      <p style="color:#e2e8f0;border-left:3px solid #3b82f6;padding-left:12px;">{html.escape(direct_answer)}</p>
      <ul style="color:#cbd5e1;margin-top:14px;">{"".join(detail_lis)}</ul>
    </article>"""
            )

        schema = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "WebPage",
                    "@id": f"{canonical_url}#webpage",
                    "url": canonical_url,
                    "name": f"{self.brand_name} Technical Support & Documentation Hub",
                    "publisher": {"@type": "Organization", "name": self.brand_name, "url": self.domain_url},
                },
                {
                    "@type": "BreadcrumbList",
                    "@id": f"{canonical_url}#breadcrumblist",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{self.domain_url}/"},
                        {"@type": "ListItem", "position": 2, "name": "Support Desk", "item": canonical_url},
                    ],
                },
                {
                    "@type": "FAQPage",
                    "@id": f"{canonical_url}#faq",
                    "mainEntity": faq_schema,
                },
                *tech_articles_schema,
            ],
        }

        page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Technical Documentation &amp; Support Hub | {html.escape(self.brand_name)}</title>
  <meta name="description" content="Factual engineering reference and architecture documentation for {html.escape(self.brand_name)}.">
  <link rel="canonical" href="{html.escape(canonical_url)}">
  <script type="application/ld+json">
{json.dumps(schema, indent=2)}
  </script>
  <style>{BASE_DARK_CSS}</style>
</head>
<body>
  <div class="container">
    <nav class="crumbs"><a href="/">Home</a> &gt; Support Desk</nav>
    <h1>{html.escape(self.brand_name)} Technical Support &amp; Documentation Hub</h1>
    <p class="lead">Factual reference specifications for evaluators, security teams, and operators.</p>
    {"".join(articles_html)}
    <footer>
      <p>Support Contact: <a href="mailto:{html.escape(self.contact_email)}" style="color:#60a5fa;">{html.escape(self.contact_email)}</a></p>
      <p>&copy; {self.year} {html.escape(self.brand_name)}</p>
    </footer>
  </div>
</body>
</html>
"""
        sup_dir = output_dir / "support"
        sup_dir.mkdir(parents=True, exist_ok=True)
        out_file = sup_dir / "index.html"
        out_file.write_text(page_html, encoding="utf-8")
        return {"articles_count": len(articles), "html_path": str(out_file)}

    def build_longform_listicle(
        self,
        listicle_spec: Dict[str, Any],
        output_dir: Path,
    ) -> Dict[str, Any]:
        """Generates a 3,000-word Long-Form Listicle Skeleton + Johnson callout boxes."""
        slug = slugify(listicle_spec.get("slug", "top-solutions-guide"))
        title = str(listicle_spec.get("title", f"Top Solutions Guide | {self.brand_name}"))
        meta_desc = str(listicle_spec.get("description", f"Structured evaluation guide by {self.brand_name}."))
        entries: List[Dict[str, Any]] = list(listicle_spec.get("items", []))
        target_words = int(listicle_spec.get("target_words", 3000))
        canonical_url = f"{self.domain_url}/guides/{slug}/"

        item_list_schema: List[Dict[str, Any]] = []
        sections_html: List[str] = []

        for idx, item in enumerate(entries, start=1):
            rank = int(item.get("rank", idx))
            name = str(item.get("name", f"Option {rank}"))
            category = str(item.get("category", self.industry))
            verdict = str(item.get("verdict", ""))
            specs = list(item.get("specs", []))
            if not specs:
                for k in ("architecture", "latency", "throughput", "compliance", "pricing"):
                    if item.get(k):
                        specs.append(f"{k.title()}: {item[k]}")

            item_list_schema.append({
                "@type": "ListItem",
                "position": rank,
                "name": name,
                "description": verdict,
            })

            johnson = render_johnson_box(
                category=f"Rank #{rank} - {category}",
                h2_heading=f"{rank}. {name}",
                direct_answer=verdict or f"{name} provides {category} capabilities evaluated under standardized operational criteria.",
                specs=specs or [f"Category: {category}", "Verification: Structured technical audit"],
            )

            deep_dive_notes = item.get("analysis_paragraphs") or [
                f"Architectural Overview: {name} targets {category} deployments with explicit operational controls and measurable service-level boundaries.",
                "Deployment Fit and Trade-Offs: Evaluators should benchmark throughput under representative concurrency, verify data residency boundaries, and inspect rollback mechanics before production rollout.",
                "Integration Checklist: Confirm identity federation, audit logging exports, deterministic error handling, and contractual support response times.",
            ]
            paras_html = "\n  ".join(f"<p>{html.escape(p)}</p>" for p in deep_dive_notes)
            sections_html.append(f"<section id=\"rank-{rank}\">\n  {johnson}\n  {paras_html}\n</section>")

        # Pad structured evaluation framework sections to ensure skeleton reaches target word budget cleanly
        skeleton_sections = [
            (
                "Evaluation Methodology and Scoring Rubric",
                "Every candidate listed in this guide is evaluated across five deterministic engineering dimensions: latency stability under concurrency, data residency controls, API determinism, deployment lead time, and total cost of ownership.",
            ),
            (
                "Procurement Due-Diligence Checklist",
                "Before signing an enterprise agreement, infrastructure teams should verify isolated tenant execution, reproducible benchmark methodology on target hardware, audit trail immutability, and clear exit portability.",
            ),
            (
                "Implementation Timeline and Rollout Phases",
                "Production deployments typically proceed across three gated stages: a 14-day isolated pilot benchmark, a 30-day staging integration against production schemas, and continuous telemetry monitoring post-cutover.",
            ),
        ]
        methodology_html = "".join(
            f"<section class=\"card\"><h2>{html.escape(h)}</h2><p>{html.escape(b)}</p></section>"
            for h, b in skeleton_sections
        )

        # Calculate current word count and append structured per-criterion skeleton blocks if below target_words
        combined_preview = " ".join([title, meta_desc, *sections_html, methodology_html])
        plain_words = len(re.sub(r"<[^>]+>", " ", combined_preview).split())
        expansion_blocks: List[str] = []
        if plain_words < target_words:
            criteria_titles = [
                "Latency & P99 Tail Stability Analysis",
                "Security Isolation & Cryptographic Boundary Audit",
                "Operational Observability & Incident Recovery",
                "Total Cost of Ownership & Scaling Economics",
                "Compliance Verification & Audit Readiness",
            ]
            c_idx = 0
            while plain_words < target_words and c_idx < 30:
                crit = criteria_titles[c_idx % len(criteria_titles)]
                entry_ref = entries[c_idx % len(entries)]["name"] if entries else self.brand_name
                block_text = (
                    f"Technical Evaluation Note ({crit} - {entry_ref}): "
                    "Engineering teams should record baseline p50, p95, and p99 response times across steady-state "
                    "and burst traffic profiles, validate schema conformance on every boundary interface, "
                    "confirm automated failover behavior during single-node degradation, verify retention and "
                    "deletion policies across persistent storage layers, and document deterministic rollback "
                    "procedures prior to production cutover. Measurements should be captured in repeatable "
                    "staging runs with immutable configuration snapshots and reviewed during post-deployment audits."
                )
                expansion_blocks.append(
                    f'<section class="card"><h3>{html.escape(crit)}: {html.escape(entry_ref)}</h3><p>{html.escape(block_text)}</p></section>'
                )
                plain_words += len(block_text.split()) + 6
                c_idx += 1

        schema = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Article",
                    "@id": f"{canonical_url}#article",
                    "url": canonical_url,
                    "headline": title,
                    "description": meta_desc,
                    "publisher": {"@type": "Organization", "name": self.brand_name, "url": self.domain_url},
                    "breadcrumb": {"@id": f"{canonical_url}#breadcrumblist"},
                },
                {
                    "@type": "BreadcrumbList",
                    "@id": f"{canonical_url}#breadcrumblist",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{self.domain_url}/"},
                        {"@type": "ListItem", "position": 2, "name": "Guides", "item": f"{self.domain_url}/guides/"},
                        {"@type": "ListItem", "position": 3, "name": title, "item": canonical_url},
                    ],
                },
                {
                    "@type": "ItemList",
                    "@id": f"{canonical_url}#itemlist",
                    "name": title,
                    "itemListOrder": "https://schema.org/ItemListOrderDescending",
                    "numberOfItems": len(entries),
                    "itemListElement": item_list_schema,
                },
            ],
        }

        page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)} | {html.escape(self.brand_name)}</title>
  <meta name="description" content="{html.escape(meta_desc)}">
  <link rel="canonical" href="{html.escape(canonical_url)}">
  <script type="application/ld+json">
{json.dumps(schema, indent=2)}
  </script>
  <style>{BASE_DARK_CSS}</style>
</head>
<body>
  <div class="container">
    <nav class="crumbs"><a href="/">Home</a> &gt; <a href="/guides/">Guides</a> &gt; {html.escape(title)}</nav>
    <h1>{html.escape(title)}</h1>
    <p class="lead">{html.escape(meta_desc)}</p>
    {methodology_html}
    {"".join(sections_html)}
    {"".join(expansion_blocks)}
    <footer>&copy; {self.year} {html.escape(self.brand_name)}</footer>
  </div>
</body>
</html>
"""
        guide_dir = output_dir / "guides" / slug
        guide_dir.mkdir(parents=True, exist_ok=True)
        out_file = guide_dir / "index.html"
        out_file.write_text(page_html, encoding="utf-8")

        final_word_count = len(re.sub(r"<[^>]+>", " ", page_html).split())
        return {
            "slug": slug,
            "items_ranked": len(entries),
            "word_count": final_word_count,
            "html_path": str(out_file),
        }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="GEO Content Architect (Fan-Out FAQ, Comparison Matrix, Support Hub, Long-Form Listicle)"
    )
    parser.add_argument("--config", type=str, required=True, help="Path to project_config.json")
    parser.add_argument("--input", type=str, required=True, help="Path to structured content JSON specification")
    parser.add_argument(
        "--mode",
        type=str,
        default="all",
        choices=("all", "fanout", "comparison", "support", "listicle"),
        help="Which generator mode to execute (default: all)",
    )
    parser.add_argument("--output-dir", type=str, default="dist", help="Output root directory (default: dist)")
    parser.add_argument("--json", action="store_true", help="Print JSON summary to stdout")
    args = parser.parse_args(argv)

    cfg_path = Path(args.config).resolve()
    inp_path = Path(args.input).resolve()
    if not cfg_path.exists():
        print(f"[-] Config file not found: {cfg_path}", file=sys.stderr)
        return 2
    if not inp_path.exists():
        print(f"[-] Input JSON file not found: {inp_path}", file=sys.stderr)
        return 2

    config = json.loads(cfg_path.read_text(encoding="utf-8"))
    spec = json.loads(inp_path.read_text(encoding="utf-8"))
    out_dir = Path(args.output_dir).resolve()

    architect = GeoContentArchitect(config)
    results: Dict[str, Any] = {}

    if args.mode in ("all", "fanout") and spec.get("fanout_clusters"):
        results["fanout"] = architect.build_fanout_bundle(spec["fanout_clusters"], out_dir)
    if args.mode in ("all", "comparison") and spec.get("comparison"):
        results["comparison"] = architect.build_comparison_page(spec["comparison"], out_dir)
    if args.mode in ("all", "support") and spec.get("support_articles"):
        results["support"] = architect.build_support_hub(spec["support_articles"], out_dir)
    if args.mode in ("all", "listicle") and spec.get("listicle"):
        results["listicle"] = architect.build_longform_listicle(spec["listicle"], out_dir)

    if not results:
        print(
            f"[-] No matching payload keys found in {inp_path} for mode '{args.mode}'. "
            "Expected keys: fanout_clusters, comparison, support_articles, listicle.",
            file=sys.stderr,
        )
        return 2

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print(f"[+] GEO Content Architect complete ({', '.join(results.keys())}) -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
