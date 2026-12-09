#!/usr/bin/env python3
"""Demand-Gated Faceted Navigation, PRG/AJAX & Schema Graph Engine.

Ported from Growth Scale Module 5 (PRG Faceted Navigation & Spider-Trap Defense):
1. Evaluates demand-gated single-facet hubs vs low-demand / multi-facet permutations.
2. Generates canonical CollectionPage + ItemList + BreadcrumbList + FAQPage JSON-LD
   HTML pages for qualifying single-facet routes.
3. Emits Nginx Post-Redirect-Get (PRG) 301 rewrites, AJAX fragment/header rules,
   and multi-facet X-Robots-Tag: noindex, follow spider-trap defenses.
4. Optionally updates an existing XML sitemap with canonical indexable facet URLs.
5. Completely brand-agnostic; driven by project_config.json and catalog JSON.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple


def slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")
    return cleaned or "item"


def match_item_to_facet(
    item: Dict[str, Any],
    facet_group: str,
    facet_slug: str,
    facet_meta: Dict[str, Any],
) -> bool:
    """Determines whether a catalog item belongs to a facet definition."""
    filter_spec = facet_meta.get("filter")
    if isinstance(filter_spec, dict):
        for field, expected in filter_spec.items():
            val = item.get(field)
            if isinstance(val, list):
                if not any(
                    str(expected).lower() == str(v).lower() or slugify(str(v)) == slugify(str(expected))
                    for v in val
                ):
                    return False
            elif str(val or "").lower() != str(expected).lower() and slugify(str(val or "")) != slugify(str(expected)):
                return False
        return True

    # Auto-match against facet_group field or common list/scalar fields
    raw_val = item.get(facet_group)
    if isinstance(raw_val, list):
        return any(slugify(str(v)) == facet_slug for v in raw_val)
    if raw_val is not None:
        return slugify(str(raw_val)) == facet_slug
    return False


def auto_discover_facets(
    items: List[Dict[str, Any]],
    facet_fields: Sequence[str],
    brand_name: str,
    base_route: str,
) -> Dict[str, Dict[str, Dict[str, Any]]]:
    """Builds facet definitions dynamically from catalog items when none are supplied."""
    discovered: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for field in facet_fields:
        group_slug = slugify(field)
        values_map: Dict[str, str] = {}
        for item in items:
            raw = item.get(field)
            if isinstance(raw, list):
                for entry in raw:
                    if entry:
                        values_map.setdefault(slugify(str(entry)), str(entry))
            elif raw:
                values_map.setdefault(slugify(str(raw)), str(raw))

        if not values_map:
            continue

        group_facets: Dict[str, Dict[str, Any]] = {}
        for val_slug, display_name in sorted(values_map.items()):
            group_facets[val_slug] = {
                "name": display_name,
                "title": f"{display_name} Solutions | {brand_name}",
                "metaDescription": f"Structured {display_name} catalog listings and specifications from {brand_name}.",
                "h1": f"{display_name} Catalog & Specifications",
                "lead": f"Filtered {field.replace('_', ' ')} catalog for {display_name} maintained by {brand_name}.",
                "filter": {field: display_name},
                "faq": [
                    {
                        "q": f"What is included in the {display_name} {field.replace('_', ' ')} catalog?",
                        "a": f"This canonical hub lists all verified {display_name} entries published under {base_route} by {brand_name}.",
                    }
                ],
            }
        discovered[group_slug] = group_facets
    return discovered


def build_faceted_html_page(
    config: Dict[str, Any],
    base_route: str,
    facet_group: str,
    facet_slug: str,
    facet_meta: Dict[str, Any],
    all_facets: Dict[str, Dict[str, Dict[str, Any]]],
    matching_items: List[Dict[str, Any]],
    indexable: bool,
) -> str:
    """Renders an accessible CollectionPage + ItemList + FAQPage HTML document."""
    brand_name = config.get("brand_name", "Catalog")
    domain_url = str(config.get("domain_url", "https://example.com")).rstrip("/")
    clean_route = "/" + base_route.strip("/")
    facet_path = f"{clean_route}/{facet_group}/{facet_slug}/"
    facet_url = f"{domain_url}{facet_path}"
    parent_url = f"{domain_url}{clean_route}/"

    robots_directive = (
        "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"
        if indexable
        else "noindex, follow, noarchive"
    )

    display_name = facet_meta.get("name", facet_slug.replace("-", " ").title())
    h1_text = facet_meta.get("h1", f"{display_name} Catalog")
    title_text = facet_meta.get("title", f"{h1_text} | {brand_name}")
    meta_desc = facet_meta.get(
        "metaDescription",
        f"Verified {display_name} entries and technical specifications from {brand_name}.",
    )
    lead_text = facet_meta.get("lead", meta_desc)

    item_list_elements = [
        {
            "@type": "ListItem",
            "position": idx + 1,
            "name": item.get("h1") or item.get("title") or item.get("name") or item.get("slug", ""),
            "url": f"{domain_url}{clean_route}/{item['slug']}/" if item.get("slug") else parent_url,
        }
        for idx, item in enumerate(matching_items)
    ]

    faq_elements = [
        {
            "@type": "Question",
            "name": qa["q"],
            "acceptedAnswer": {"@type": "Answer", "text": qa["a"]},
        }
        for qa in facet_meta.get("faq", [])
        if qa.get("q") and qa.get("a")
    ]

    graph: List[Dict[str, Any]] = [
        {
            "@type": "CollectionPage",
            "@id": f"{facet_url}#collection",
            "url": facet_url,
            "name": h1_text,
            "description": meta_desc,
            "isPartOf": {
                "@type": "WebSite",
                "@id": f"{domain_url}/#website",
                "name": brand_name,
                "url": f"{domain_url}/",
            },
            "breadcrumb": {"@id": f"{facet_url}#breadcrumblist"},
        },
        {
            "@type": "BreadcrumbList",
            "@id": f"{facet_url}#breadcrumblist",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{domain_url}/"},
                {"@type": "ListItem", "position": 2, "name": clean_route.strip("/").title(), "item": parent_url},
                {"@type": "ListItem", "position": 3, "name": display_name, "item": facet_url},
            ],
        },
        {
            "@type": "ItemList",
            "@id": f"{facet_url}#itemlist",
            "name": f"{display_name} Items",
            "numberOfItems": len(matching_items),
            "itemListElement": item_list_elements,
        },
    ]
    if faq_elements:
        graph.append({
            "@type": "FAQPage",
            "@id": f"{facet_url}#faq",
            "mainEntity": faq_elements,
        })

    schema_json = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2)

    cards_html: List[str] = []
    for item in matching_items:
        slug = html.escape(str(item.get("slug", "")))
        item_title = html.escape(str(item.get("h1") or item.get("title") or item.get("name") or slug))
        item_desc = html.escape(str(item.get("metaDescription") or item.get("description") or item.get("keyBenefit") or ""))
        badges = item.get("badges") or item.get("complianceBadges") or item.get("tags") or []
        badge_html = "".join(
            f'<span class="badge">{html.escape(str(b))}</span>'
            for b in list(badges)[:3]
        )
        item_href = f"{clean_route}/{slug}/" if slug else f"{clean_route}/"
        cards_html.append(
            f"""      <article class="card">
        <div>
          <div class="badges">{badge_html}</div>
          <h2><a href="{item_href}">{item_title}</a></h2>
          <p>{item_desc}</p>
        </div>
        <div class="card-footer">
          <a href="{item_href}">Inspect Specifications &rarr;</a>
        </div>
      </article>"""
        )

    pills_html: List[str] = []
    for grp, facets in all_facets.items():
        for f_slug, f_meta in facets.items():
            active_cls = "pill active" if (grp == facet_group and f_slug == facet_slug) else "pill"
            pills_html.append(
                f'<a class="{active_cls}" href="{clean_route}/{grp}/{f_slug}/">{html.escape(str(f_meta.get("name", f_slug)))}</a>'
            )

    faq_blocks: List[str] = []
    for qa in facet_meta.get("faq", []):
        if qa.get("q") and qa.get("a"):
            faq_blocks.append(
                f"""      <div class="faq-item">
        <h3>{html.escape(qa['q'])}</h3>
        <p>{html.escape(qa['a'])}</p>
      </div>"""
            )

    faq_section = ""
    if faq_blocks:
        faq_section = f"""    <section class="faq-section">
      <h2>Technical Specifications FAQ</h2>
      {"".join(faq_blocks)}
    </section>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title_text)}</title>
  <meta name="description" content="{html.escape(meta_desc)}">
  <link rel="canonical" href="{html.escape(facet_url)}">
  <meta name="robots" content="{robots_directive}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{html.escape(title_text)}">
  <meta property="og:description" content="{html.escape(meta_desc)}">
  <meta property="og:url" content="{html.escape(facet_url)}">
  <meta property="og:site_name" content="{html.escape(brand_name)}">
  <script type="application/ld+json">
{schema_json}
  </script>
  <style>
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: #020617; color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; line-height: 1.6; }}
    header {{ border-bottom: 1px solid #1e293b; padding: 1rem 1.5rem; background: #020617; }}
    .wrap {{ max-width: 1160px; margin: 0 auto; padding: 2rem 1.5rem; }}
    .nav-bar {{ max-width: 1160px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; }}
    .brand {{ color: #f8fafc; text-decoration: none; font-weight: 800; font-size: 1.15rem; }}
    .crumbs {{ font-size: 0.85rem; color: #94a3b8; margin-bottom: 1.25rem; }}
    .crumbs a {{ color: #38bdf8; text-decoration: none; }}
    h1 {{ font-size: 2rem; margin: 0.5rem 0 0.75rem; line-height: 1.25; }}
    .lead {{ color: #94a3b8; max-width: 860px; margin-bottom: 1.5rem; }}
    .pills {{ background: #0f172a; border: 1px solid #1e293b; border-radius: 10px; padding: 1rem; display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 2rem; }}
    .pill {{ padding: 0.35rem 0.8rem; border-radius: 9999px; font-size: 0.8rem; text-decoration: none; color: #cbd5e1; background: #1e293b; }}
    .pill.active {{ background: #38bdf8; color: #020617; font-weight: 700; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 1.25rem; }}
    .card {{ background: #0f172a; border: 1px solid #1e293b; border-radius: 10px; padding: 1.25rem; display: flex; flex-direction: column; justify-content: space-between; }}
    .card h2 {{ font-size: 1.1rem; margin: 0.5rem 0; }}
    .card h2 a {{ color: #f8fafc; text-decoration: none; }}
    .card p {{ font-size: 0.9rem; color: #94a3b8; }}
    .card-footer {{ border-top: 1px solid #1e293b; padding-top: 0.75rem; margin-top: 1rem; }}
    .card-footer a {{ color: #38bdf8; font-size: 0.85rem; font-weight: 600; text-decoration: none; }}
    .badge {{ display: inline-block; font-size: 0.7rem; font-weight: 600; color: #38bdf8; background: rgba(56,189,248,0.1); border: 1px solid rgba(56,189,248,0.25); padding: 0.15rem 0.5rem; border-radius: 9999px; margin-right: 0.35rem; }}
    .faq-section {{ margin-top: 3rem; border-top: 1px solid #1e293b; padding-top: 2rem; }}
    .faq-item {{ background: #0f172a; border: 1px solid #1e293b; border-radius: 8px; padding: 1.25rem; margin-bottom: 1rem; }}
    .faq-item h3 {{ margin: 0 0 0.5rem; font-size: 1.05rem; }}
    .faq-item p {{ margin: 0; color: #94a3b8; font-size: 0.92rem; }}
    footer {{ border-top: 1px solid #1e293b; padding: 2rem 1.5rem; text-align: center; color: #64748b; font-size: 0.85rem; }}
  </style>
</head>
<body>
  <header>
    <div class="nav-bar">
      <a class="brand" href="/">{html.escape(brand_name)}</a>
      <nav><a href="{clean_route}/" style="color:#38bdf8;text-decoration:none;font-weight:600;">Catalog</a></nav>
    </div>
  </header>
  <main class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">
      <a href="/">Home</a> &gt; <a href="{clean_route}/">{html.escape(clean_route.strip('/').title())}</a> &gt; <span>{html.escape(display_name)}</span>
    </nav>
    <section>
      <div style="font-size:0.75rem;font-weight:700;color:#38bdf8;text-transform:uppercase;">
        {"Canonical Indexable Hub" if indexable else "Demand-Gated Non-Indexed Facet"} &bull; {len(matching_items)} Entries
      </div>
      <h1>{html.escape(h1_text)}</h1>
      <p class="lead">{html.escape(lead_text)}</p>
      <div class="pills">{"".join(pills_html)}</div>
    </section>
    <section class="grid">
{chr(10).join(cards_html)}
    </section>
{faq_section}
  </main>
  <footer>
    <p>&copy; {datetime.now(timezone.utc).year} {html.escape(brand_name)} &bull; <a href="/sitemap.xml" style="color:#64748b;">Sitemap</a></p>
  </footer>
</body>
</html>
"""


class FacetedNavigationEngine:
    """Builds demand-gated canonical facet hubs, Nginx PRG/AJAX rules, and sitemap updates."""

    def __init__(
        self,
        config: Dict[str, Any],
        catalog_data: Any,
        base_route: str = "/catalog",
        min_items: int = 1,
        min_demand: int = 0,
        facet_fields: Sequence[str] = ("category", "hubCategory", "sector", "complianceBadges", "tags"),
    ) -> None:
        self.config = config
        self.base_route = "/" + base_route.strip("/")
        self.min_items = min_items
        self.min_demand = min_demand

        if isinstance(catalog_data, dict):
            self.items: List[Dict[str, Any]] = list(catalog_data.get("items") or catalog_data.get("solutions") or [])
            raw_facets = catalog_data.get("facets")
        elif isinstance(catalog_data, list):
            self.items = list(catalog_data)
            raw_facets = None
        else:
            raise ValueError("Catalog JSON must be a list of items or an object containing 'items'.")

        if isinstance(raw_facets, dict) and raw_facets:
            self.facets: Dict[str, Dict[str, Dict[str, Any]]] = raw_facets
        else:
            self.facets = auto_discover_facets(
                self.items,
                facet_fields=facet_fields,
                brand_name=config.get("brand_name", "Brand"),
                base_route=self.base_route,
            )

    def generate_nginx_rules(self, indexable_facets: List[Tuple[str, str]]) -> str:
        """Generates PRG single-facet 301 rewrites, AJAX fragment headers, and multi-facet noindex rules."""
        brand_name = self.config.get("brand_name", "Portable SEO")
        facet_groups = sorted(self.facets.keys())
        group_pattern = "|".join(re.escape(g) for g in facet_groups) if facet_groups else "facet"

        lines = [
            "# ===========================================================================",
            f"# {brand_name.upper()} NGINX PRG / AJAX FACETED NAVIGATION & SPIDER-TRAP DEFENSE",
            f"# Generated: {datetime.now(timezone.utc).isoformat()}",
            "# ===========================================================================",
            "",
            "# 1. Demand-Gated Single-Facet PRG 301 Redirects to Canonical Hub URLs",
        ]
        for grp, slug in indexable_facets:
            lines.append(
                f'if ($arg_{grp} = "{slug}") {{ return 301 {self.base_route}/{grp}/{slug}/; }}'
            )

        lines.extend([
            "",
            "# 2. Multi-Facet Permutations: Allow AJAX/UX filtering without crawl indexation",
            f'if ($args ~* "({group_pattern})=.*&({group_pattern})=") {{',
            '    add_header X-Robots-Tag "noindex, follow, noarchive" always;',
            "}",
            "",
            "# 3. AJAX Partial / Dynamic Filter Fragments: Prevent indexation of partial payloads",
            'if ($http_x_requested_with = "XMLHttpRequest") {',
            '    add_header X-Robots-Tag "noindex, follow" always;',
            "}",
            "",
            "# 4. Strip Crawler Parameter Pollution",
            'if ($args ~* "(session_id|sort|order|page_size|utm_)") {',
            '    add_header X-Robots-Tag "noindex, follow" always;',
            "}",
            "",
        ])
        return "\n".join(lines)

    def run(
        self,
        output_dir: Path,
        nginx_out: Optional[Path] = None,
        sitemap_path: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Generates facet pages, Nginx PRG rules, and optionally updates sitemap.xml."""
        domain_url = str(self.config.get("domain_url", "https://example.com")).rstrip("/")
        route_dir = output_dir / self.base_route.strip("/")
        route_dir.mkdir(parents=True, exist_ok=True)

        indexable_facets: List[Tuple[str, str]] = []
        canonical_urls: List[str] = []
        gated_out_urls: List[str] = []
        generated_paths: List[str] = []

        for grp, facets in self.facets.items():
            for f_slug, f_meta in facets.items():
                matching = [
                    item
                    for item in self.items
                    if match_item_to_facet(item, grp, f_slug, f_meta)
                ]
                demand_val = int(f_meta.get("demand_volume", self.min_demand))
                indexable = len(matching) >= self.min_items and demand_val >= self.min_demand

                html_content = build_faceted_html_page(
                    config=self.config,
                    base_route=self.base_route,
                    facet_group=grp,
                    facet_slug=f_slug,
                    facet_meta=f_meta,
                    all_facets=self.facets,
                    matching_items=matching,
                    indexable=indexable,
                )
                target_dir = route_dir / grp / f_slug
                target_dir.mkdir(parents=True, exist_ok=True)
                out_file = target_dir / "index.html"
                out_file.write_text(html_content, encoding="utf-8")
                generated_paths.append(str(out_file))

                full_url = f"{domain_url}{self.base_route}/{grp}/{f_slug}/"
                if indexable:
                    indexable_facets.append((grp, f_slug))
                    canonical_urls.append(full_url)
                else:
                    gated_out_urls.append(full_url)

        nginx_rules = self.generate_nginx_rules(indexable_facets)
        if nginx_out is not None:
            nginx_out.parent.mkdir(parents=True, exist_ok=True)
            nginx_out.write_text(nginx_rules, encoding="utf-8")

        sitemap_updated = False
        if sitemap_path is not None and sitemap_path.exists() and canonical_urls:
            content = sitemap_path.read_text(encoding="utf-8")
            now_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            additions = [
                f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{now_date}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.85</priority>\n  </url>"
                for u in canonical_urls
                if f"<loc>{u}</loc>" not in content
            ]
            if additions and "</urlset>" in content:
                content = content.replace("</urlset>", "\n".join(additions) + "\n</urlset>")
                sitemap_path.write_text(content, encoding="utf-8")
                sitemap_updated = True

        return {
            "items_indexed": len(self.items),
            "facet_groups": len(self.facets),
            "canonical_facets_created": len(canonical_urls),
            "demand_gated_noindex_facets": len(gated_out_urls),
            "canonical_urls": canonical_urls,
            "generated_paths": generated_paths,
            "nginx_rules_written": str(nginx_out) if nginx_out else None,
            "sitemap_updated": sitemap_updated,
        }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Demand-Gated Faceted Navigation & PRG Schema Builder"
    )
    parser.add_argument("--config", type=str, required=True, help="Path to project_config.json")
    parser.add_argument("--catalog", type=str, required=True, help="Path to catalog JSON file")
    parser.add_argument("--output-dir", type=str, default="dist", help="Output root directory (default: dist)")
    parser.add_argument("--base-route", type=str, default="/catalog", help="Base URL route (default: /catalog)")
    parser.add_argument("--nginx-out", type=str, default=None, help="Output path for Nginx PRG rules")
    parser.add_argument("--sitemap", type=str, default=None, help="Optional sitemap.xml path to update")
    parser.add_argument("--min-items", type=int, default=1, help="Minimum matching items for indexation (default: 1)")
    parser.add_argument("--min-demand", type=int, default=0, help="Minimum demand_volume for indexation (default: 0)")
    parser.add_argument(
        "--facet-fields",
        type=str,
        default="category,hubCategory,sector,complianceBadges,tags",
        help="Comma-separated item fields for auto-discovered facets",
    )
    parser.add_argument("--json", action="store_true", help="Print JSON summary to stdout")
    args = parser.parse_args(argv)

    cfg_path = Path(args.config).resolve()
    cat_path = Path(args.catalog).resolve()
    if not cfg_path.exists():
        print(f"[-] Config file not found: {cfg_path}", file=sys.stderr)
        return 2
    if not cat_path.exists():
        print(f"[-] Catalog file not found: {cat_path}", file=sys.stderr)
        return 2

    config = json.loads(cfg_path.read_text(encoding="utf-8"))
    catalog_data = json.loads(cat_path.read_text(encoding="utf-8"))
    fields = tuple(f.strip() for f in args.facet_fields.split(",") if f.strip())

    engine = FacetedNavigationEngine(
        config=config,
        catalog_data=catalog_data,
        base_route=args.base_route,
        min_items=args.min_items,
        min_demand=args.min_demand,
        facet_fields=fields,
    )

    stats = engine.run(
        output_dir=Path(args.output_dir).resolve(),
        nginx_out=Path(args.nginx_out).resolve() if args.nginx_out else None,
        sitemap_path=Path(args.sitemap).resolve() if args.sitemap else None,
    )

    if args.json:
        print(json.dumps(stats, indent=2))
    else:
        print(
            f"[+] Faceted Navigation Complete: {stats['canonical_facets_created']} canonical hubs, "
            f"{stats['demand_gated_noindex_facets']} non-indexed hubs ({stats['items_indexed']} catalog items)."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
