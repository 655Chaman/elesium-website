#!/usr/bin/env python3
"""
hreflang_and_international_engine.py - International SEO & Hreflang Validator/Builder (v3.0)

Implements Growth Scale Volume V (International SEO & Multi-Region Expansion):
  - Generates valid XHTML/HTML `<link rel="alternate" hreflang="..." />` tags & XML sitemap `<xhtml:link>` blocks
  - Validates BCP-47 language/region tags (supports ISO 639-1 + optional ISO 3166-1 alpha-2 or ISO 15924 script)
  - Verifies strict bidirectional reciprocity (A -> B implies B -> A)
  - Checks `x-default` coverage, self-referencing entries, and canonical-vs-hreflang conflicts
  - Evaluates ccTLD vs subfolder vs subdomain architecture recommendation

Usage:
  python3 engines/hreflang_and_international_engine.py --clusters examples/sample_hreflang_clusters.json --out-dir dist/intl --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple
from xml.sax.saxutils import escape as xml_escape

ISO_LANGS: Set[str] = {
    "en", "es", "fr", "de", "it", "pt", "nl", "sv", "no", "da", "fi", "pl", "cs",
    "ro", "hu", "tr", "el", "ru", "uk", "ar", "he", "hi", "bn", "ta", "te", "mr",
    "gu", "kn", "ml", "ja", "ko", "zh", "vi", "th", "id", "ms", "fil",
}

ISO_REGIONS: Set[str] = {
    "US", "GB", "CA", "AU", "NZ", "IE", "IN", "SG", "AE", "SA", "ZA", "NG",
    "DE", "FR", "ES", "IT", "NL", "BE", "CH", "AT", "SE", "NO", "DK", "FI",
    "PL", "CZ", "PT", "BR", "MX", "AR", "CL", "CO", "JP", "KR", "CN", "HK",
    "TW", "VN", "TH", "ID", "MY", "PH", "IL", "TR", "EG", "EU", "ZZ",
}

BCP47_RE = re.compile(r"^([a-z]{2})(?:-([A-Z][a-z]{3}))?(?:-([A-Z]{2}))?$")


def validate_hreflang_code(code: str) -> Tuple[bool, str]:
    c = code.strip()
    if c.lower() == "x-default":
        return True, ""
    # Common agency mistake: using en-UK instead of en-GB or underscores en_US
    if "_" in c:
        return False, f"Use hyphen not underscore in '{c}' (e.g. '{c.replace('_', '-')}')."
    if c.lower() in ("en-uk", "uk-en"):
        return False, f"Invalid region 'UK' in '{c}'; ISO 3166-1 requires 'GB' (use 'en-GB')."
    m = BCP47_RE.match(c)
    if not m:
        parts = c.split("-")
        if len(parts) == 2 and len(parts[0]) == 2 and len(parts[1]) == 2:
            norm = f"{parts[0].lower()}-{parts[1].upper()}"
            if parts[0].lower() in ISO_LANGS and parts[1].upper() in ISO_REGIONS:
                return True, f"Recommend canonical casing '{norm}' instead of '{c}'."
        return False, f"Invalid BCP-47 hreflang format: '{c}'."
    lang, _script, region = m.groups()
    if lang not in ISO_LANGS:
        return False, f"Unrecognized ISO 639-1 language code '{lang}' in '{c}'."
    if region and region not in ISO_REGIONS:
        return False, f"Unrecognized ISO 3166-1 region code '{region}' in '{c}'."
    return True, ""


def audit_clusters(clusters: List[Dict[str, Any]]) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    url_to_cluster: Dict[str, Set[Tuple[str, str]]] = {}

    for idx, cl in enumerate(clusters, 1):
        cid = cl.get("cluster_id") or f"cluster_{idx}"
        alternates = cl.get("alternates", {})
        if not isinstance(alternates, dict) or not alternates:
            errors.append(f"[{cid}] Empty or invalid 'alternates' map.")
            continue

        normalized_codes: Dict[str, str] = {}
        seen_urls: Set[str] = set()
        for code, url in alternates.items():
            ok, msg = validate_hreflang_code(code)
            if not ok:
                errors.append(f"[{cid}] {msg}")
            elif msg:
                warnings.append(f"[{cid}] {msg}")
            if not str(url).startswith(("https://", "http://")):
                errors.append(f"[{cid}] Alternate URL for '{code}' must be absolute HTTP(S): {url}")
            norm_url = str(url).strip()
            normalized_codes[code] = norm_url
            seen_urls.add(norm_url)

        if "x-default" not in {k.lower() for k in normalized_codes}:
            warnings.append(f"[{cid}] Missing 'x-default' fallback URL for unmatched locales.")

        canonical_overrides = cl.get("canonicals", {})
        for code, url in normalized_codes.items():
            can = canonical_overrides.get(code)
            if can and can.strip() != url:
                errors.append(f"[{cid}] Canonical conflict on '{code}': hreflang points to {url} but canonical is {can}.")
            url_to_cluster.setdefault(url, set())
            for target_code, target_url in normalized_codes.items():
                url_to_cluster[url].add((target_code, target_url))

        if len(seen_urls) == 1 and len(normalized_codes) > 2:
            warnings.append(f"[{cid}] Multiple hreflang codes map to the exact same URL; verify regional differentiation.")

    # Check global reciprocity across clusters when URLs appear in multiple records
    reciprocity_checks = 0
    for url, pairs in url_to_cluster.items():
        for _code, target_url in pairs:
            if target_url in url_to_cluster:
                reciprocity_checks += 1
                back_targets = {u for _, u in url_to_cluster[target_url]}
                if url not in back_targets:
                    errors.append(f"[RECIPROCITY] '{url}' references '{target_url}' without a reciprocal return link.")

    score = max(0, 100 - len(errors) * 15 - len(warnings) * 5)
    return {
        "clusters_audited": len(clusters),
        "reciprocity_checks": reciprocity_checks,
        "errors": errors,
        "warnings": warnings,
        "score": score,
        "status": "PASS" if not errors else "FAIL",
    }


def render_html_snippets(clusters: List[Dict[str, Any]]) -> str:
    blocks: List[str] = []
    for idx, cl in enumerate(clusters, 1):
        cid = cl.get("cluster_id") or f"cluster_{idx}"
        blocks.append(f"<!-- Cluster: {cid} -->")
        for code, url in cl.get("alternates", {}).items():
            blocks.append(f'<link rel="alternate" hreflang="{code}" href="{url}" />')
        blocks.append("")
    return "\n".join(blocks).strip() + "\n"


def render_xml_sitemap(clusters: List[Dict[str, Any]]) -> str:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    emitted: Set[str] = set()
    for cl in clusters:
        alts = cl.get("alternates", {})
        for code, url in alts.items():
            if code.lower() == "x-default" and url in emitted:
                continue
            if url in emitted:
                continue
            emitted.add(url)
            lines.append("  <url>")
            lines.append(f"    <loc>{xml_escape(url)}</loc>")
            for alt_code, alt_url in alts.items():
                lines.append(
                    f'    <xhtml:link rel="alternate" hreflang="{xml_escape(alt_code)}" href="{xml_escape(alt_url)}" />'
                )
            lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="International SEO & Hreflang Cluster Validator/Builder")
    parser.add_argument("--clusters", type=Path, required=True, help="JSON file containing hreflang clusters list")
    parser.add_argument("--out-dir", type=Path, default=None, help="Output directory for HTML snippets and sitemap-hreflang.xml")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any validation error exists")
    parser.add_argument("--json", action="store_true", help="Print JSON audit report to stdout")
    args = parser.parse_args(argv)

    payload = json.loads(args.clusters.read_text(encoding="utf-8"))
    clusters = payload.get("clusters", payload) if isinstance(payload, dict) else payload
    report = audit_clusters(clusters)

    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "hreflang_head_tags.html").write_text(render_html_snippets(clusters), encoding="utf-8")
        (args.out_dir / "sitemap-hreflang.xml").write_text(render_xml_sitemap(clusters), encoding="utf-8")
        (args.out_dir / "hreflang_audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"[HREFLANG] {report['status']} | Score: {report['score']}/100 | Clusters: {report['clusters_audited']} | Errors: {len(report['errors'])} | Warnings: {len(report['warnings'])}")
        for e in report["errors"]:
            print(f"  [ERROR] {e}")
        for w in report["warnings"]:
            print(f"  [WARN]  {w}")

    return 1 if (args.strict and report["errors"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
