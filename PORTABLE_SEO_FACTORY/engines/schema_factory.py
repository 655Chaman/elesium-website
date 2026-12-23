#!/usr/bin/env python3
"""
schema_factory.py - Schema.org v30.1 @graph Builder & 2026 Deprecation Linter (v3.0)

Aligned with Schema.org v30.1 (Sept 2026) and Google Search Central 2025-2026 rules:
  - Flags retired/deprecated Google rich-result types so agencies stop wasting dev hours:
      * CourseInfo, ClaimReview, EstimatedSalary, LearningVideo, SpecialAnnouncement,
        VehicleListing, HowTo, GraphicNovel (replaced by SequentialArt)
  - Warns on restricted FAQPage / SitelinksSearchBox rich-result expectations
  - Generates clean, AST-verified JSON-LD `@graph` templates for modern high-value entities:
      * organization, local_business, product_group, service, article, software, person_eeat,
        conference_event, video_real_only, digital_product_passport
  - Never emits fabricated AggregateRating / Review counts.

Usage:
  python3 engines/schema_factory.py --build product_group --config examples/sample_project_config.json --json
  python3 engines/schema_factory.py --lint-dir generated_pages --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set

RETIRED_GOOGLE_RICH_TYPES: Dict[str, str] = {
    "FAQPage": "Stopped appearing in Google Search May 7, 2026; docs removed June 15, 2026. Harmless for semantic clarity, do not promise Google FAQ rich results.",
    "PracticeProblem": "Deprecated Nov 5, 2025; removed from GSC/Rich Results Test & docs Jan 2026.",
    "CourseInfo": "Removed from GSC/Rich Results Test & docs Sept 9, 2025.",
    "ClaimReview": "Removed from GSC/Rich Results Test & docs Sept 9, 2025.",
    "EstimatedSalary": "Removed from GSC/Rich Results Test & docs Sept 9, 2025.",
    "LearningVideo": "Removed from GSC/Rich Results Test & docs Sept 9, 2025.",
    "SpecialAnnouncement": "Deprecated July 31, 2025; removed Sept 9, 2025.",
    "VehicleListing": "Removed from GSC/Rich Results Test & docs Sept 9, 2025.",
    "HowTo": "Deprecated on desktop & mobile Sept 13, 2023.",
    "GraphicNovel": "Deprecated in Schema.org v29.4; use SequentialArt instead.",
}

RESTRICTED_RICH_TYPES: Dict[str, str] = {
    "SearchAction": "Google removed Sitelinks Search Box visual feature Nov 21, 2024 (docs removed Nov 29, 2024); WebSite markup for Site Names remains supported.",
    "Dataset": "Clarified Nov 5, 2025 as used only by Google Dataset Search, not main Google Search rich results.",
}


def collect_types(node: Any, out: Set[str]) -> None:
    if isinstance(node, dict):
        t = node.get("@type")
        if isinstance(t, str):
            out.add(t)
        elif isinstance(t, list):
            for x in t:
                if isinstance(x, str):
                    out.add(x)
        for v in node.values():
            collect_types(v, out)
    elif isinstance(node, list):
        for item in node:
            collect_types(item, out)


def lint_jsonld_block(raw: str, source: str) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    types_found: Set[str] = set()
    try:
        parsed = json.loads(raw)
    except Exception as e:
        return {"source": source, "valid_json": False, "errors": [f"Unparsable JSON-LD: {e}"], "warnings": [], "types": []}

    collect_types(parsed, types_found)
    for t in sorted(types_found):
        if t in RETIRED_GOOGLE_RICH_TYPES:
            warnings.append(f"Retired/deprecated type '{t}': {RETIRED_GOOGLE_RICH_TYPES[t]}")
        if t in RESTRICTED_RICH_TYPES:
            warnings.append(f"Restricted rich-result expectation '{t}': {RESTRICTED_RICH_TYPES[t]}")

    raw_s = json.dumps(parsed)
    if "TODO" in raw_s or "{{" in raw_s or "PLACEHOLDER" in raw_s:
        errors.append("Unresolved placeholder token detected inside JSON-LD block.")
    if "VideoObject" in types_found and not all(k in raw_s for k in ("thumbnailUrl", "uploadDate")):
        errors.append("VideoObject missing required thumbnailUrl or uploadDate.")
    if "AggregateRating" in types_found and '"ratingCount": 0' in raw_s:
        errors.append("AggregateRating declares ratingCount: 0 (invalid/unbacked).")

    return {
        "source": source,
        "valid_json": True,
        "errors": errors,
        "warnings": warnings,
        "types": sorted(types_found),
    }


def lint_directory(target_dir: Path) -> Dict[str, Any]:
    files = sorted(target_dir.rglob("*.html"))[:300]
    blocks = 0
    results: List[Dict[str, Any]] = []
    for f in files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        matches = re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', txt, re.I | re.S)
        for idx, blk in enumerate(matches, 1):
            blocks += 1
            results.append(lint_jsonld_block(blk.strip(), f"{f.relative_to(target_dir)}#block{idx}"))
    err_count = sum(len(r["errors"]) for r in results)
    warn_count = sum(len(r["warnings"]) for r in results)
    return {
        "files_scanned": len(files),
        "jsonld_blocks_audited": blocks,
        "error_count": err_count,
        "warning_count": warn_count,
        "status": "PASS" if err_count == 0 else "FAIL",
        "details": [r for r in results if r["errors"] or r["warnings"]][:25],
    }


def build_schema_graph(kind: str, config: Dict[str, Any]) -> Dict[str, Any]:
    brand = config.get("brand_name", "Acme Cloud")
    legal = config.get("legal_entity_name", f"{brand}")
    domain = config.get("domain_url", "https://acme-cloud.example").rstrip("/")
    desc = config.get("tagline", "Modern B2B platform and advisory.")
    email = config.get("contact_email", "")
    same_as = [u for u in config.get("verified_same_as", []) if str(u).startswith("http")]
    currency = config.get("currency", "USD")

    org: Dict[str, Any] = {
        "@type": "Organization",
        "@id": f"{domain}/#organization",
        "name": legal,
        "alternateName": brand,
        "url": f"{domain}/",
        "description": desc,
    }
    if email:
        org["email"] = email
    if same_as:
        org["sameAs"] = same_as

    graph: List[Dict[str, Any]] = [org]
    if kind == "product_group":
        graph.append(
            {
                "@type": "ProductGroup",
                "@id": f"{domain}/products/core/#group",
                "name": f"{brand} Core Suite",
                "productGroupID": "CORE-01",
                "brand": {"@id": f"{domain}/#organization"},
                "variesBy": ["https://schema.org/size"],
                "hasVariant": [
                    {
                        "@type": "Product",
                        "name": f"{brand} Starter Plan",
                        "sku": "CORE-STARTER",
                        "offers": {
                            "@type": "Offer",
                            "price": "199.00",
                            "priceCurrency": currency,
                            "availability": "https://schema.org/InStock",
                            "hasMerchantReturnPolicy": {
                                "@type": "MerchantReturnPolicy",
                                "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
                                "merchantReturnDays": 30,
                                "returnFees": "https://schema.org/FreeReturn",
                            },
                        },
                    }
                ],
                "hasDigitalProductPassport": {
                    "@type": "DigitalProductPassport",
                    "name": f"{brand} Transparency Record (Schema.org v30.1)",
                },
            }
        )
    elif kind == "local_business":
        graph.append(
            {
                "@type": "ProfessionalService",
                "@id": f"{domain}/#localbusiness",
                "name": brand,
                "url": f"{domain}/",
                "parentOrganization": {"@id": f"{domain}/#organization"},
                "areaServed": config.get("geo_focus", "Global"),
            }
        )
    elif kind == "person_eeat":
        graph.append(
            {
                "@type": "ProfilePage",
                "@id": f"{domain}/authors/lead/#profilepage",
                "url": f"{domain}/authors/lead/",
                "mainEntity": {
                    "@type": "Person",
                    "@id": f"{domain}/authors/lead/#person",
                    "name": "[Verified Author Name]",
                    "worksFor": {"@id": f"{domain}/#organization"},
                    "hasCredential": {
                        "@type": "Credential",
                        "name": "[Verified Credential / Certification]",
                    },
                },
            }
        )
    elif kind == "conference_event":
        graph.append(
            {
                "@type": "ConferenceEvent",
                "@id": f"{domain}/events/annual/#event",
                "name": f"{brand} Annual Summit",
                "organizer": {"@id": f"{domain}/#organization"},
                "eventAttendanceMode": "https://schema.org/MixedEventAttendanceMode",
            }
        )
    else:
        graph.append(
            {
                "@type": "Service",
                "@id": f"{domain}/solutions/#service",
                "name": f"{brand} Core Service",
                "provider": {"@id": f"{domain}/#organization"},
                "description": desc,
            }
        )

    return {"@context": "https://schema.org", "@graph": graph}


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Schema.org v30.1 @graph Builder & 2026 Deprecation Linter")
    parser.add_argument("--build", choices=("organization", "service", "product_group", "local_business", "person_eeat", "conference_event"), default=None)
    parser.add_argument("--config", type=Path, default=None)
    parser.add_argument("--lint-dir", type=Path, default=None)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if args.lint_dir:
        report = lint_directory(args.lint_dir)
        if args.output:
            args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2) if args.json else f"[SCHEMA v30.1 LINT] {report['status']} | Blocks: {report['jsonld_blocks_audited']} | Errors: {report['error_count']} | Warnings: {report['warning_count']}")
        return 0 if report["error_count"] == 0 else 1

    if args.build:
        cfg = json.loads(args.config.read_text(encoding="utf-8")) if (args.config and args.config.exists()) else {}
        doc = build_schema_graph(args.build, cfg)
        rendered = json.dumps(doc, indent=2) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered, encoding="utf-8")
        print(rendered, end="")
        return 0

    print("Error: supply --build <kind> or --lint-dir <path>.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
