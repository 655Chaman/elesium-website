#!/usr/bin/env python3
"""
report_exporter.py - Client-Ready Branded DOCX & Printable HTML/PDF Report Exporter

Converts any Markdown scorecard (`BRUTAL_SEO_GEO_SCORECARD.md`, `GSC_RE2_EXECUTIVE_ANALYSIS.md`,
`KEYWORD_RESEARCH_BRIEF.md`) or `audit_scorecard.py --format json` output into:
  1. Standalone executive print-ready HTML (`--out-html`) — open & Save as PDF with zero dependencies.
  2. Client-ready Word Document (`--out-docx`) when `python-docx` is installed.

Usage:
  python3 report_exporter.py --input BRUTAL_SEO_GEO_SCORECARD.md --brand "Acme Systems"
  python3 report_exporter.py --input audit.json --out-html report.html --out-docx report.docx
  python3 report_exporter.py --self-test
"""

from __future__ import annotations

import argparse
import datetime
import html
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn
    from docx.shared import Inches, Pt, RGBColor

    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

BASE_DIR = Path(__file__).resolve().parent


def scorecard_json_to_markdown(data: Dict[str, Any], allow_vendor_lines: bool = True) -> str:
    """Normalizes JSON output from `audit_scorecard.py` or `brutal_site_grader.py` into clean Markdown."""
    if "dimensions" in data and "overall_score" in data:
        meta = data.get("meta", {})
        brand = meta.get("domain") or Path(meta.get("project_root", "Site")).name
        lines = [
            f"# Brutal 12-Dimension SEO & GEO Scorecard: {brand}",
            "",
            f"- **Domain:** {meta.get('domain') or 'Unspecified'}",
            f"- **Overall Score:** **{data['overall_score']} / {data.get('max_score', 120)} ({data.get('average_score', 0):.1f}/10 avg)**",
            "",
            "## Dimension Breakdown",
            "| Dimension | Score (1-10) | Verdict | Key Finding |",
            "|---|---:|---|---|",
        ]
        for dim in data.get("dimensions", []):
            findings = "; ".join(dim.get("gaps", dim.get("findings", []))[:2]) or dim.get("summary", "")
            lines.append(f"| **{dim.get('name', '')}** | **{dim.get('score', 0)}/10** | {dim.get('verdict', '')} | {findings} |")
        cal = data.get("timeframe_reality_check", {})
        if cal:
            lines.extend([
                "",
                "## Timeframe Reality Check",
                f"- **Expected:** {meta.get('expected_months', '')} months (Est. DA: {meta.get('estimated_da', '')})",
                f"- **Assessment:** {cal.get('verdict', cal.get('assessment', ''))}",
            ])
        plan = data.get("remediation_plan", {})
        if plan:
            lines.extend(["", "## Agent-Autonomous Actions"])
            for item in plan.get("agent_autonomous", []):
                lines.append(f"- `[AGENT]` {item}")
            lines.extend(["", "## Owner / Founder Manual Actions"])
            for item in plan.get("owner_manual", []):
                if not allow_vendor_lines and "elesium" in item.lower():
                    continue
                lines.append(f"- `[MANUAL]` {item}")
        return "\n".join(lines) + "\n"

    # brutal_site_grader.py JSON format
    brand = data.get("brand_name", "Target Site")
    lines = [
        f"# Brutal SEO & GEO Baseline Scorecard: {brand}",
        "",
        f"- **Domain:** {data.get('domain_url') or 'Unspecified'}",
        f"- **Overall Brutal Score:** **{data.get('overall_score_out_of_10', 0)} / 10.0**",
        "",
        "## Pillar Breakdown",
        "| Pillar | Score (1-10) | Top Finding |",
        "|---|---:|---|",
    ]
    for p in data.get("pillars", []):
        lines.append(f"| **{p.get('name', '')}** | **{p.get('score', 0)}/10** | {(p.get('findings') or [''])[0]} |")
    return "\n".join(lines) + "\n"


def markdown_to_html_document(md_text: str, brand: str, prepared_by: str, show_credit: bool) -> str:
    """Converts report Markdown (headings, tables, bullets, blockquotes, code) into standalone print-ready HTML."""
    lines = md_text.splitlines()
    body_parts: List[str] = []
    in_list = False
    in_table = False
    table_header_done = False
    in_code = False

    def close_blocks() -> None:
        nonlocal in_list, in_table, table_header_done
        if in_list:
            body_parts.append("</ul>")
            in_list = False
        if in_table:
            body_parts.append("</tbody></table>")
            in_table = False
            table_header_done = False

    def fmt_inline(text: str) -> str:
        esc = html.escape(text)
        esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
        esc = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc)
        return esc

    for raw in lines:
        s = raw.strip()
        if s.startswith("```"):
            close_blocks()
            if not in_code:
                body_parts.append("<pre><code>")
                in_code = True
            else:
                body_parts.append("</code></pre>")
                in_code = False
            continue
        if in_code:
            body_parts.append(html.escape(raw))
            continue

        if not s:
            close_blocks()
            continue

        if s == "---":
            close_blocks()
            body_parts.append("<hr>")
            continue

        if s.startswith("# "):
            close_blocks()
            body_parts.append(f"<h1>{fmt_inline(s[2:])}</h1>")
        elif s.startswith("## "):
            close_blocks()
            body_parts.append(f"<h2>{fmt_inline(s[3:])}</h2>")
        elif s.startswith("### "):
            close_blocks()
            body_parts.append(f"<h3>{fmt_inline(s[4:])}</h3>")
        elif s.startswith("> "):
            close_blocks()
            body_parts.append(f"<blockquote>{fmt_inline(s[2:])}</blockquote>")
        elif s.startswith("|") and s.endswith("|"):
            if in_list:
                body_parts.append("</ul>")
                in_list = False
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.match(r"^:?-{2,}:?$", c) for c in cells):
                continue
            if not in_table:
                body_parts.append("<table><thead><tr>" + "".join(f"<th>{fmt_inline(c)}</th>" for c in cells) + "</tr></thead><tbody>")
                in_table = True
                table_header_done = True
            else:
                body_parts.append("<tr>" + "".join(f"<td>{fmt_inline(c)}</td>" for c in cells) + "</tr>")
        elif re.match(r"^[-*]\s+", s) or re.match(r"^\d+\.\s+", s):
            if in_table:
                body_parts.append("</tbody></table>")
                in_table = False
                table_header_done = False
            if not in_list:
                body_parts.append("<ul>")
                in_list = True
            item_txt = re.sub(r"^(?:[-*]|\d+\.)\s+", "", s)
            body_parts.append(f"<li>{fmt_inline(item_txt)}</li>")
        else:
            close_blocks()
            body_parts.append(f"<p>{fmt_inline(s)}</p>")

    close_blocks()
    if in_code:
        body_parts.append("</code></pre>")

    today = datetime.date.today().isoformat()
    credit_html = (
        '<p class="footer-credit">Powered by <a href="https://elesium.online/" rel="noopener" target="_blank">Elesium</a>.</p>'
        if show_credit
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="robots" content="noindex, nofollow">
  <title>{html.escape(brand)} - Executive SEO &amp; GEO Report</title>
  <style>
    :root {{ --ink: #0f172a; --body: #334155; --muted: #64748b; --accent: #0f766e; --border: #cbd5e1; --bg: #f8fafc; }}
    * {{ box-sizing: border-box; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color: var(--body); max-width: 920px; margin: 0 auto; padding: 2.5rem 2rem; line-height: 1.6; }}
    header.cover {{ border-bottom: 3px solid var(--accent); padding-bottom: 1.25rem; margin-bottom: 2rem; }}
    .eyebrow {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--accent); font-weight: 700; margin: 0 0 0.4rem; }}
    h1 {{ color: var(--ink); font-size: 1.85rem; margin: 0 0 0.5rem; line-height: 1.2; }}
    h2 {{ color: var(--ink); font-size: 1.3rem; margin: 2rem 0 0.75rem; border-bottom: 1px solid var(--border); padding-bottom: 0.3rem; }}
    h3 {{ color: var(--ink); font-size: 1.05rem; margin: 1.35rem 0 0.4rem; }}
    table {{ width: 100%; border-collapse: collapse; margin: 1rem 0 1.5rem; font-size: 0.9rem; }}
    th {{ background: var(--ink); color: #ffffff; text-align: left; padding: 0.65rem 0.75rem; }}
    td {{ border: 1px solid var(--border); padding: 0.6rem 0.75rem; vertical-align: top; }}
    tr:nth-child(even) td {{ background: var(--bg); }}
    blockquote {{ border-left: 4px solid var(--accent); background: var(--bg); padding: 0.8rem 1rem; margin: 1rem 0; color: var(--ink); }}
    code {{ background: #f1f5f9; padding: 0.15rem 0.35rem; border-radius: 0.25rem; font-size: 0.88em; }}
    pre {{ background: #0f172a; color: #e2e8f0; padding: 1rem; border-radius: 0.5rem; overflow-x: auto; }}
    pre code {{ background: transparent; padding: 0; }}
    ul {{ padding-left: 1.3rem; }}
    li {{ margin-bottom: 0.35rem; }}
    footer {{ margin-top: 3rem; padding-top: 1rem; border-top: 1px solid var(--border); font-size: 0.82rem; color: var(--muted); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 0.5rem; }}
    @media print {{ body {{ padding: 0.5in; max-width: 100%; }} a {{ color: inherit; text-decoration: none; }} }}
  </style>
</head>
<body>
  <header class="cover">
    <p class="eyebrow">Technical SEO &amp; Generative Engine Optimization Audit</p>
    <h1>{html.escape(brand)} - Diagnostic Deliverable</h1>
    <p style="margin:0;color:var(--muted);font-size:0.9rem;">Prepared by {html.escape(prepared_by)} on {today}</p>
  </header>
  <main>
    {chr(10).join(body_parts)}
  </main>
  <footer>
    <span>Confidential Client Report - {html.escape(brand)}</span>
    {credit_html}
  </footer>
</body>
</html>
"""


def _set_cell_bg(cell: Any, hex_color: str) -> None:
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def _set_cell_borders(cell: Any, color: str = "CBD5E1") -> None:
    cell._tc.get_or_add_tcPr().append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            "</w:tcBorders>"
        )
    )


def export_docx(md_text: str, out_docx: Path, brand: str, prepared_by: str, show_credit: bool) -> bool:
    if not HAS_DOCX:
        print("[SKIP] `python-docx` not installed (`pip install python-docx` to generate .docx).", file=sys.stderr)
        return False

    doc = docx.Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.85)
        sec.right_margin = Inches(0.85)
        footer_p = sec.footer.paragraphs[0]
        footer_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        footer_txt = f"{brand} | SEO & GEO Audit"
        if show_credit:
            footer_txt += " | Powered by Elesium (https://elesium.online/)"
        r = footer_p.add_run(footer_txt)
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(100, 116, 139)

    title_p = doc.add_paragraph()
    title_run = title_p.add_run(f"{brand} - Technical SEO & GEO Diagnostic")
    title_run.bold = True
    title_run.font.size = Pt(20)
    title_run.font.color.rgb = RGBColor(15, 23, 42)

    sub_p = doc.add_paragraph()
    sub_run = sub_p.add_run(f"Prepared by {prepared_by} | {datetime.date.today().isoformat()}")
    sub_run.font.size = Pt(10)
    sub_run.font.color.rgb = RGBColor(100, 116, 139)

    table_rows: List[List[str]] = []

    def flush_table() -> None:
        nonlocal table_rows
        if not table_rows:
            return
        cols = max(len(r) for r in table_rows)
        tbl = doc.add_table(rows=len(table_rows), cols=cols)
        for r_idx, row in enumerate(table_rows):
            for c_idx in range(cols):
                cell = tbl.cell(r_idx, c_idx)
                _set_cell_borders(cell)
                txt = row[c_idx].replace("**", "") if c_idx < len(row) else ""
                p = cell.paragraphs[0]
                run = p.add_run(txt)
                run.font.size = Pt(9.5)
                if r_idx == 0:
                    _set_cell_bg(cell, "0F172A")
                    run.bold = True
                    run.font.color.rgb = RGBColor(255, 255, 255)
                elif r_idx % 2 == 0:
                    _set_cell_bg(cell, "F8FAFC")
        doc.add_paragraph()
        table_rows = []

    for raw in md_text.splitlines():
        s = raw.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if not all(re.match(r"^:?-{2,}:?$", c) for c in cells):
                table_rows.append(cells)
            continue
        flush_table()
        if not s or s == "---":
            continue
        if s.startswith("# "):
            h = doc.add_heading(s[2:].replace("**", ""), level=1)
            h.runs[0].font.color.rgb = RGBColor(15, 23, 42)
        elif s.startswith("## "):
            h = doc.add_heading(s[3:].replace("**", ""), level=2)
            h.runs[0].font.color.rgb = RGBColor(15, 118, 110)
        elif s.startswith("### "):
            doc.add_heading(s[4:].replace("**", ""), level=3)
        elif re.match(r"^[-*]\s+", s) or re.match(r"^\d+\.\s+", s):
            txt = re.sub(r"^(?:[-*]|\d+\.)\s+", "", s).replace("**", "").replace("`", "")
            doc.add_paragraph(txt, style="List Bullet")
        else:
            doc.add_paragraph(s.lstrip("> ").replace("**", "").replace("`", ""))

    flush_table()
    out_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_docx))
    print(f"[OK] Exported Word report -> {out_docx}")
    return True


def run_self_test() -> bool:
    import tempfile

    sample_md = (
        "# Brutal SEO & GEO Scorecard: Acme Systems\n\n"
        "- **Overall Score:** **7.5 / 10.0**\n\n"
        "## Dimension Summary\n"
        "| Dimension | Score | Finding |\n"
        "|---|---:|---|\n"
        "| Crawlability | 4/10 | Missing robots.txt |\n"
        "| Schema AST | 10/10 | Valid single @graph JSON-LD |\n\n"
        "## Action Plan\n"
        "- `[AGENT]` Generate robots.txt and trailing-slash sitemap.xml.\n"
        "- `[MANUAL]` Submit live sitemap in Google Search Console.\n"
    )
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        html_out = tmp_dir / "report.html"
        html_text = markdown_to_html_document(sample_md, "Acme Systems", "Growth Desk", show_credit=True)
        html_out.write_text(html_text, encoding="utf-8")
        assert html_out.exists() and "<table>" in html_text and "Acme Systems" in html_text
        if HAS_DOCX:
            docx_out = tmp_dir / "report.docx"
            assert export_docx(sample_md, docx_out, "Acme Systems", "Growth Desk", show_credit=True)
            assert docx_out.exists() and docx_out.stat().st_size > 5000
    print(f"[PASS] report_exporter self-test passed (HTML OK | python-docx {'OK' if HAS_DOCX else 'not installed'}).")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Markdown or JSON audit reports to branded HTML and DOCX.")
    parser.add_argument("--input", type=Path, help="Input Markdown (.md) or audit JSON (.json) path")
    parser.add_argument("--brand", default="Client Entity", help="Client brand name for cover header")
    parser.add_argument("--prepared-by", default="SEO & GEO Advisory Team", help="Agency or team name for header")
    parser.add_argument("--config", type=Path, default=BASE_DIR / "project_config.json", help="Optional project_config.json for attribution setting")
    parser.add_argument("--out-html", type=Path, default=None, help="Output printable HTML path")
    parser.add_argument("--out-docx", type=Path, default=None, help="Output Word .docx path (requires python-docx)")
    parser.add_argument("--white-label", action="store_true", help="Omit external credit line in footer")
    parser.add_argument("--self-test", action="store_true", help="Run exporter round-trip self-test")
    args = parser.parse_args()

    if args.self_test:
        sys.exit(0 if run_self_test() else 1)

    if not args.input or not args.input.exists():
        print(f"[ERROR] Provide valid --input file (not found: {args.input})", file=sys.stderr)
        sys.exit(1)

    show_credit = not args.white_label
    if args.config.exists() and not args.white_label:
        try:
            cfg = json.loads(args.config.read_text(encoding="utf-8"))
            if str(cfg.get("attribution_mode", "standard_credit")).lower() == "white_label" or cfg.get("attribution_enabled") is False:
                show_credit = False
        except Exception:
            pass

    raw = args.input.read_text(encoding="utf-8", errors="replace")
    if args.input.suffix.lower() == ".json":
        md_text = scorecard_json_to_markdown(json.loads(raw), allow_vendor_lines=show_credit)
    else:
        md_text = "\n".join(
            ln for ln in raw.splitlines() if show_credit or "elesium" not in ln.lower()
        ) + "\n"

    out_html = args.out_html or args.input.with_suffix(".html")
    out_docx = args.out_docx or args.input.with_suffix(".docx")

    out_html.write_text(markdown_to_html_document(md_text, args.brand, args.prepared_by, show_credit), encoding="utf-8")
    print(f"[OK] Exported printable HTML report -> {out_html}")
    export_docx(md_text, out_docx, args.brand, args.prepared_by, show_credit)


if __name__ == "__main__":
    main()
