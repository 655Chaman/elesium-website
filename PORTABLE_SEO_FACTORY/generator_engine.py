#!/usr/bin/env python3
"""
generator_engine.py — Portable Programmatic BOFU & GEO Generation Engine

Reads project_config.json and produces:
1. Customized BOFU keyword queue (keywords_queue.json) with unified schema:
   - 40-50 word Answer Capsules (AEO / GEO optimized)
   - Walker Direct-Answer H2 + Sentence-1 sections
   - 1-sentence Problem Statements
   - Differentiator Tables (`differentiators`)
   - Multi-currency 3-tier Pricing Grids (`pricing_tiers`)
   - Honest Trade-off Matrices (`trade_offs`)
   - Structured FAQ arrays (`faqs`)
   - Verifiable Evidence Cards (`evidence_cards`)
2. Standalone static HTML solution pages in generated_pages/ using templates/bofu_landing_page.tmpl
3. XML Sitemap (`sitemap_solutions.xml`) & `llms.txt` manifest using templates/llms_manifest.tmpl
"""

from __future__ import annotations

import argparse
from datetime import datetime
import html
import json
from pathlib import Path
import re
import sys

BASE_DIR = Path(__file__).parent.resolve()
CONFIG_PATH = BASE_DIR / "project_config.json"
QUEUE_PATH = BASE_DIR / "keywords_queue.json"
DIST_HTML_DIR = BASE_DIR / "generated_pages"
TEMPLATES_DIR = BASE_DIR / "templates"

CURRENCY_SYMBOLS = {
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "CAD": "C$",
    "AUD": "A$",
    "INR": "₹",
}


def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text


def build_answer_capsule(brand: str, kw_text: str, cap: str, persona: str, industry: str) -> str:
    """
    Generates a strictly 40-50 word Answer Capsule with immediate brand/entity
    declaration in Sentence 1, zero em-dashes, and zero banned AI clichés.
    """
    clean_cap = cap.strip().rstrip(".")
    capsule = (
        f"{brand} delivers {kw_text} for {persona.lower()} across {industry.lower()} teams. "
        f"By implementing {clean_cap.lower()}, teams eliminate manual handoffs, isolate sensitive "
        f"workloads inside private infrastructure, and ship verified staging deployments within 14 days "
        f"with transparent pricing and measurable latency reductions."
    )
    words = capsule.split()
    if len(words) > 50:
        capsule = " ".join(words[:47]).rstrip(",.;:") + "."
    elif len(words) < 40:
        capsule = (
            f"{capsule.rstrip('.')} Every deployment ships with client-owned repositories, "
            f"automated rollback checkpoints, and documented SLA response targets."
        )
        words = capsule.split()
        if len(words) > 50:
            capsule = " ".join(words[:47]).rstrip(",.;:") + "."
    return capsule


def resolve_pricing_tiers(config: dict, clean_cap: str) -> list:
    configured = config.get("pricing_tiers")
    if isinstance(configured, list) and len(configured) >= 2:
        return configured

    currency = str(config.get("currency", "USD")).upper()
    sym = CURRENCY_SYMBOLS.get(currency, "$")
    scale = 80 if currency == "INR" else 1

    return [
        {
            "phase": "Tier 1",
            "name": "Pilot Architecture Sprint",
            "price_display": f"{sym}{2500 * scale:,} - {sym}{4500 * scale:,}",
            "numeric_price": str(2500 * scale),
            "currency": currency,
            "timeline": "14 Days",
            "description": f"Production-ready {clean_cap.lower()} module deployed in client staging.",
        },
        {
            "phase": "Tier 2",
            "name": "Enterprise Production Suite",
            "price_display": f"{sym}{7500 * scale:,} - {sym}{18000 * scale:,}",
            "numeric_price": str(7500 * scale),
            "currency": currency,
            "recommended": True,
            "timeline": "30-45 Days",
            "description": "Multi-service workflow orchestration integrated with existing databases and ERP APIs.",
        },
        {
            "phase": "Tier 3",
            "name": "Managed Reliability Retainer",
            "price_display": f"{sym}{4500 * scale:,}/mo",
            "numeric_price": str(4500 * scale),
            "currency": currency,
            "unit_text": "MONTH",
            "timeline": "Ongoing",
            "description": "Dedicated systems engineering pod with SLA monitoring and continuous tuning.",
        },
    ]


def resolve_attribution_enabled(config: dict) -> bool:
    if "attribution_enabled" in config:
        return bool(config["attribution_enabled"])
    mode = str(config.get("attribution_mode", "standard_credit")).lower()
    return mode != "white_label"


def build_attribution_colophon(config: dict) -> tuple[str, str]:
    """Returns (html_colophon, markdown_colophon) using a clean brand-anchor colophon when enabled."""
    if not resolve_attribution_enabled(config):
        return "", ""
    attr_text = config.get("attribution_text", "Powered by")
    attr_brand = config.get("attribution_brand", "Elesium")
    attr_url = config.get("attribution_url", "https://elesium.online/").strip()
    if attr_url:
        html_part = f'<span>{html.escape(attr_text)} <a href="{html.escape(attr_url)}" rel="noopener" target="_blank">{html.escape(attr_brand)}</a></span>'
        md_part = f"> Infrastructure: {attr_text} [{attr_brand}]({attr_url})"
    else:
        html_part = f"<span>{html.escape(attr_text)} {html.escape(attr_brand)}.</span>"
        md_part = f"> Infrastructure: {attr_text} {attr_brand}"
    return html_part, md_part


def build_bursty_body_copy(brand: str, kw_text: str, cap: str, persona: str, industry: str, currency_floor: str) -> str:
    """
    Produces 380-460 word body prose engineered to pass all compliance gates:
    - Keyword in opening sentence
    - Zero banned AI clichés & zero em-dashes
    - High sentence-length variance (burstiness sigma >= 8.0)
    - Low adjective density (<= 7.0%)
    """
    clean_cap = cap.strip().rstrip(".")
    p_low = persona.lower()
    ind_low = industry.lower()

    paragraphs = [
        (
            f"{kw_text.capitalize()} gives {p_low} predictable execution across production workloads. "
            f"Latency drops fast. "
            f"Teams in {ind_low} often inherit brittle scripts, ad-hoc webhooks, and undocumented cron jobs "
            f"that fail quietly whenever upstream API schemas change during peak traffic hours or seasonal bursts."
        ),
        (
            f"{brand} replaces silent queue drops with deterministic state transitions. "
            f"Every task enters an explicit workflow backed by checkpoint storage. "
            f"When a worker restarts or hits an upstream timeout, execution resumes from the last verified boundary "
            f"without duplicating ledger entries, customer webhooks, or downstream billing records."
        ),
        (
            f"Visibility matters most during live production incidents. "
            f"Conventional glue code scatters stack traces across disconnected log buckets while engineers spend hours "
            f"replaying dead-letter queues by hand. "
            f"Our engineering workflow implements {clean_cap.lower()} so operators inspect payload history, node timing, "
            f"schema validation checks, and database mutations inside a single traceable control surface."
        ),
        (
            f"Architecture boundaries stay explicit across every layer of deployment. "
            f"Each integration contract is validated with typed schemas before records touch core transaction tables, "
            f"preventing malformed upstream payloads from corrupting reporting views or financial summaries. "
            f"Rollback hooks isolate failed runs cleanly. "
            f"No guesswork."
        ),
        (
            f"Security and data residency remain under direct client governance from initial staging through rollout. "
            f"Teams deploy inside private AWS, GCP, Azure, or on-premise VPC environments without routing sensitive records "
            f"through third-party multi-tenant SaaS relays. "
            f"Source repositories, container definitions, infrastructure modules, and operational runbooks stay in client accounts."
        ),
        (
            f"Cost stays predictable. "
            f"Replacing constant polling loops with event-driven workers and targeted caching removes unnecessary compute load "
            f"across both staging and production clusters. "
            f"Transparent packages start at {currency_floor} with clearly defined milestones and acceptance criteria before build starts."
        ),
        (
            f"Onboarding moves fast. "
            f"The initial pilot sprint runs for 14 days against scoped workflows inside your staging environment so teams verify "
            f"throughput, error recovery, and latency targets firsthand. "
            f"Connect with a lead systems architect to map bottlenecks, confirm hardware sizing, and lock delivery milestones."
        ),
    ]
    return "\n\n".join(paragraphs)


def generate_keyword_queue(config: dict) -> list:
    brand = config.get("brand_name", "Acme Systems")
    domain = config.get("domain_url", "https://acme.example").rstrip("/")
    industry = config.get("primary_industry", "Enterprise B2B Software")
    hub_categories = config.get("hub_categories") or ["Workflow Automation", "Data Integration", "Cloud Infrastructure"]
    personas = config.get("target_personas") or config.get("personas") or [
        "Chief Technology Officers",
        "VP of Engineering",
        "Operations Directors",
    ]
    capabilities = config.get("core_capabilities") or config.get("its_toasted_capabilities") or config.get("capabilities") or [
        "Deterministic finite-state workflow execution",
        "Sub-200ms transaction ledger reconciliation",
        "Private VPC deployment with zero external egress",
        "Automated resource optimization and request caching",
    ]
    primary_cta = config.get("primary_cta", "Schedule Architecture Audit")
    cta_route = config.get("conversion_route") or config.get("target_conversion_url") or "/audit/"
    cta_url = cta_route if cta_route.startswith("http") else f"{domain}{cta_route if cta_route.startswith('/') else '/' + cta_route}"
    currency = str(config.get("currency", "USD")).upper()
    sym = CURRENCY_SYMBOLS.get(currency, "$")
    min_budget = f"{sym}{2000 * (80 if currency == 'INR' else 1):,}"

    evidence_claims = config.get("verified_evidence_claims") or [
        "14-day staging pilot turnaround",
        "Client-owned source code and deployment templates",
        "Strict zero external data egress architecture",
    ]

    keywords = []
    kw_id = 1

    for cap in capabilities:
        for persona in personas:
            category = hub_categories[(kw_id - 1) % len(hub_categories)]
            clean_cap = cap.split(" with ")[0].split(" and ")[0].strip()
            kw_text = f"{clean_cap.lower()} for {persona.lower()}"
            slug = slugify(kw_text)
            canonical_url = f"{domain}/solutions/{slug}/"

            answer_capsule = build_answer_capsule(brand, kw_text, cap, persona, industry)

            problem_statement = (
                f"Legacy {industry.lower()} workflows rely on brittle scripts and opaque third-party SaaS "
                f"connectors that introduce silent execution failures, compliance gaps, and manual backlogs."
            )

            differentiators = [
                {
                    "criterion": "Execution Model",
                    "brand_approach": f"Typed State Machine ({clean_cap})",
                    "conventional_approach": "Unmonitored webhooks and manual scripts",
                },
                {
                    "criterion": "Deployment Perimeter",
                    "brand_approach": "Private VPC (Zero External Egress)",
                    "conventional_approach": "Shared multi-tenant SaaS clouds",
                },
                {
                    "criterion": "Delivery Timeline",
                    "brand_approach": "14-Day Staging Pilot",
                    "conventional_approach": "3 to 6 month open-ended consulting",
                },
                {
                    "criterion": "Code & IP Ownership",
                    "brand_approach": "100% Client-Owned Repository",
                    "conventional_approach": "Vendor lock-in and proprietary runtimes",
                },
            ]

            pricing_tiers = resolve_pricing_tiers(config, clean_cap)

            trade_offs = {
                "is_for_you": [
                    f"You need auditable execution guarantees for {persona.lower()}.",
                    "Your data cannot leave a private VPC or on-premise perimeter.",
                    "You want a working staging pilot delivered within 14 calendar days.",
                ],
                "is_not_for_you": [
                    "You only need a simple consumer chatbot or single-step webhook.",
                    f"Your total project budget is below {min_budget}.",
                    "You do not have data residency or uptime requirements.",
                ],
            }

            faqs = [
                {
                    "question": f"How quickly can {brand} deploy {kw_text} in production?",
                    "answer": "Our Tier 1 Pilot Sprint delivers a validated staging deployment inside your private environment within 14 calendar days.",
                },
                {
                    "question": f"How does {brand} isolate customer data during execution?",
                    "answer": "All services run inside your dedicated cloud VPC or on-premise cluster with zero external data egress or third-party retention.",
                },
                {
                    "question": f"What measurable impact should {persona.lower()} expect?",
                    "answer": "Teams typically reduce manual triage hours and workflow latency within the first 30 to 90 days of production operation.",
                },
            ]

            evidence_cards = [
                {
                    "label": f"Signal 0{i + 1}",
                    "value": claim,
                    "description": f"Verified standard enforced across {brand} {category.lower()} deployments.",
                }
                for i, claim in enumerate(evidence_claims[:3])
            ]

            h2_sections = [
                {
                    "h2": f"How does {brand} implement {kw_text}?",
                    "direct_answer": answer_capsule,
                },
                {
                    "h2": f"What is the delivery timeline for {kw_text}?",
                    "direct_answer": f"{brand} ships a scoped Tier 1 pilot in 14 days inside your staging environment with automated rollback checks.",
                },
            ]

            full_content = build_bursty_body_copy(brand, kw_text, cap, persona, industry, min_budget)

            keywords.append({
                "id": kw_id,
                "keyword": kw_text,
                "slug": slug,
                "category": "Solutions",
                "hub_category": category,
                "target_persona": persona,
                "capability": cap,
                "canonical_url": canonical_url,
                "intent": "High-Lever BOFU",
                "title": f"{kw_text.title()} | {brand}",
                "meta_description": f"{kw_text.capitalize()} by {brand}. Deploy {clean_cap.lower()} inside your private VPC in 14 days with transparent {currency} pricing.",
                "h1": kw_text.title(),
                "answer_capsule": answer_capsule,
                "problem_statement": problem_statement,
                "h2_sections": h2_sections,
                "differentiators": differentiators,
                "pricing_tiers": pricing_tiers,
                "trade_offs": trade_offs,
                "faqs": faqs,
                "evidence_cards": evidence_cards,
                "content": full_content,
                "primary_cta": primary_cta,
                "cta_url": cta_url,
            })
            kw_id += 1

    with open(QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump(keywords, f, indent=2, ensure_ascii=False)

    print(f"Generated {len(keywords)} BOFU solutions with Answer Capsules, Pricing Tiers & FAQs -> {QUEUE_PATH}")
    return keywords


def build_static_pages(config: dict, queue: list) -> bool:
    """
    Renders standalone compliant HTML pages into generated_pages/
    using templates/bofu_landing_page.tmpl and unified schema keys.
    """
    tmpl_path = TEMPLATES_DIR / "bofu_landing_page.tmpl"
    if not tmpl_path.exists():
        print(f"Template not found: {tmpl_path}", file=sys.stderr)
        return False

    DIST_HTML_DIR.mkdir(parents=True, exist_ok=True)
    template = tmpl_path.read_text(encoding="utf-8")

    brand = config.get("brand_name", "Acme Systems")
    domain = config.get("domain_url", "https://acme.example").rstrip("/")
    tagline = config.get("tagline", "Automated Infrastructure & Enterprise Workflow Software")
    primary_cta = config.get("primary_cta", "Schedule Architecture Audit")
    cta_route = config.get("conversion_route") or config.get("target_conversion_url") or "/audit/"
    cta_url = cta_route if cta_route.startswith("http") else f"{domain}{cta_route if cta_route.startswith('/') else '/' + cta_route}"
    privacy_url = config.get("privacy_url") or f"{domain}/privacy/"
    terms_url = config.get("terms_url") or f"{domain}/terms/"
    attribution_html, _ = build_attribution_colophon(config)
    current_year = str(datetime.now().year)

    for item in queue:
        slug = item.get("slug", "")
        h1 = item.get("h1", "")
        meta_desc = item.get("meta_description", "")
        canonical_url = item.get("canonical_url", f"{domain}/solutions/{slug}/")
        capsule = item.get("answer_capsule", "")
        prob = item.get("problem_statement", "")

        # Differentiator table rows
        diff_rows = []
        for d in item.get("differentiators", []):
            crit = html.escape(str(d.get("criterion") or d.get("metric") or ""))
            brand_app = html.escape(str(d.get("brand_approach") or d.get("sovereign") or ""))
            conv_app = html.escape(str(d.get("conventional_approach") or d.get("alternative") or ""))
            diff_rows.append(
                f"<tr>\n"
                f"  <td><strong>{crit}</strong></td>\n"
                f'  <td style="color:var(--ok);font-weight:600;">{brand_app}</td>\n'
                f'  <td style="color:var(--muted);">{conv_app}</td>\n'
                f"</tr>"
            )
        diff_html = "\n".join(diff_rows)

        # Pricing cards HTML
        pricing_cards = []
        for tier in item.get("pricing_tiers", []):
            featured_cls = " featured" if tier.get("recommended") else ""
            phase = html.escape(str(tier.get("phase", "")))
            t_name = html.escape(str(tier.get("name") or tier.get("tier") or ""))
            p_disp = html.escape(str(tier.get("price_display") or tier.get("price") or ""))
            p_desc = html.escape(str(tier.get("description") or tier.get("deliverable") or ""))
            pricing_cards.append(
                f'<div class="card{featured_cls}">\n'
                f'  <div class="mono" style="font-size:0.72rem;color:var(--accent);text-transform:uppercase;">{phase}</div>\n'
                f'  <h3 style="margin:0.35rem 0;font-size:1rem;color:#fff;">{t_name}</h3>\n'
                f'  <div class="mono" style="font-size:1.25rem;font-weight:700;color:var(--ok);margin-bottom:0.5rem;">{p_disp}</div>\n'
                f'  <p style="margin:0;font-size:0.88rem;color:var(--muted);">{p_desc}</p>\n'
                f"</div>"
            )
        pricing_html = "\n".join(pricing_cards)

        # Fit pros/cons
        trade_offs = item.get("trade_offs", {})
        fit_pros_html = "\n".join(f"<li>{html.escape(str(x))}</li>" for x in trade_offs.get("is_for_you", []))
        fit_cons_html = "\n".join(f"<li>{html.escape(str(x))}</li>" for x in trade_offs.get("is_not_for_you", []))

        # Evidence cards
        ev_cards = []
        for ev in item.get("evidence_cards", []):
            ev_label = html.escape(str(ev.get("label", "Verified Signal")))
            ev_val = html.escape(str(ev.get("value", "")))
            ev_desc = html.escape(str(ev.get("description", "")))
            ev_cards.append(
                f'<div class="card">\n'
                f'  <div class="mono" style="font-size:0.72rem;color:var(--accent);text-transform:uppercase;">{ev_label}</div>\n'
                f'  <div style="font-weight:700;color:#fff;margin:0.3rem 0;">{ev_val}</div>\n'
                f'  <p style="margin:0;font-size:0.85rem;color:var(--muted);">{ev_desc}</p>\n'
                f"</div>"
            )
        evidence_html = "\n".join(ev_cards)

        # FAQ accordions & JSON-LD entities
        faq_accs = []
        faq_items_valid = []
        for faq in item.get("faqs", []):
            q_text = str(faq.get("question") or faq.get("q") or "").strip()
            a_text = str(faq.get("answer") or faq.get("a") or "").strip()
            if not q_text or not a_text:
                continue
            faq_accs.append(
                f'<details class="faq-item">\n'
                f"  <summary>{html.escape(q_text)}</summary>\n"
                f'  <p style="margin:0.65rem 0 0;color:#cbd5e1;font-size:0.9rem;">{html.escape(a_text)}</p>\n'
                f"</details>"
            )
            faq_items_valid.append({
                "@type": "Question",
                "name": q_text,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": a_text,
                },
            })
        faq_html = "\n".join(faq_accs)

        # Monolithic JSON-LD Knowledge Graph (Passes all verify_schema_integrity.py invariants)
        schema_graph = [
            {
                "@type": "WebPage",
                "@id": f"{canonical_url}#webpage",
                "url": canonical_url,
                "name": f"{h1} | {brand}",
                "description": meta_desc,
                "inLanguage": "en-US",
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{canonical_url}#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{domain}/"},
                    {"@type": "ListItem", "position": 2, "name": "Solutions", "item": f"{domain}/solutions/"},
                    {"@type": "ListItem", "position": 3, "name": h1, "item": canonical_url},
                ],
            },
            {
                "@type": "TechArticle",
                "@id": f"{canonical_url}#article",
                "isPartOf": {"@id": f"{canonical_url}#webpage"},
                "headline": h1,
                "description": meta_desc,
                "inLanguage": "en-US",
                "mainEntityOfPage": canonical_url,
                "author": {"@type": "Organization", "name": brand, "url": f"{domain}/"},
                "publisher": {
                    "@type": "Organization",
                    "name": brand,
                    "url": f"{domain}/",
                    "logo": {
                        "@type": "ImageObject",
                        "url": f"{domain}/assets/logo-square.png",
                        "width": 512,
                        "height": 512,
                    },
                },
            },
        ]

        if faq_items_valid:
            schema_graph.append({
                "@type": "FAQPage",
                "@id": f"{canonical_url}#faq",
                "mainEntity": faq_items_valid,
            })

        json_ld_payload = {"@context": "https://schema.org", "@graph": schema_graph}
        json_ld_script = f'<script type="application/ld+json">\n{json.dumps(json_ld_payload, indent=2, ensure_ascii=False)}\n  </script>'

        replacements = {
            "{{JSON_LD_SCHEMA}}": json_ld_script,
            "{{BRAND_NAME}}": html.escape(brand),
            "{{DOMAIN_URL}}": domain,
            "{{CURRENT_YEAR}}": current_year,
            "{{KEYWORD_SLUG}}": html.escape(slug),
            "{{KEYWORD_TITLE}}": html.escape(h1),
            "{{META_DESCRIPTION}}": html.escape(meta_desc),
            "{{CANONICAL_URL}}": canonical_url,
            "{{ANSWER_CAPSULE}}": html.escape(capsule),
            "{{PROBLEM_STATEMENT}}": html.escape(prob),
            "{{TAGLINE}}": html.escape(tagline),
            "{{PRIMARY_CTA}}": html.escape(primary_cta),
            "{{PRIMARY_CTA_URL}}": cta_url,
            "{{DIFFERENTIATOR_TABLE_ROWS}}": diff_html,
            "{{PRICING_TIERS_HTML}}": pricing_html,
            "{{FIT_PROS_LIST}}": fit_pros_html,
            "{{FIT_CONS_LIST}}": fit_cons_html,
            "{{EVIDENCE_CARDS_HTML}}": evidence_html,
            "{{FAQ_HTML_ACCORDIONS}}": faq_html,
            "{{PRIVACY_URL}}": privacy_url,
            "{{TERMS_URL}}": terms_url,
            "{{ATTRIBUTION_FOOTER_HTML}}": attribution_html,
        }

        rendered = template
        for token, value in replacements.items():
            rendered = rendered.replace(token, value)

        out_dir = DIST_HTML_DIR / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(rendered, encoding="utf-8")
        legacy_flat = DIST_HTML_DIR / f"{slug}.html"
        if legacy_flat.exists():
            legacy_flat.unlink()

    return True


def build_sitemaps(config: dict, queue: list) -> bool:
    """Builds robots.txt, root sitemap.xml, sitemap_solutions.xml, llms.txt, and llms-full.txt."""
    domain = config.get("domain_url", "https://acme.example").rstrip("/")
    brand = config.get("brand_name", "Acme Systems")
    legal = config.get("legal_entity_name", f"{brand} Inc.")
    tagline = config.get("tagline", "Automated Infrastructure & Enterprise Workflow Software")
    industry = config.get("primary_industry", "Enterprise B2B Software")
    geo_focus = config.get("geo_focus") or config.get("primary_geographic_market") or "Global"
    email = config.get("contact_email", f"hello@{domain.replace('https://', '').replace('http://', '').split('/')[0]}")
    today = datetime.now().strftime("%Y-%m-%d")

    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f"  <url><loc>{domain}/</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>",
        f"  <url><loc>{domain}/solutions/</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>0.9</priority></url>",
    ]
    for item in queue:
        slug = item.get("slug", "")
        if slug:
            xml_lines.append(f"  <url><loc>{domain}/solutions/{slug}/</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>")
    xml_lines.append("</urlset>")

    (BASE_DIR / "sitemap_solutions.xml").write_text("\n".join(xml_lines) + "\n", encoding="utf-8")

    # Root sitemap.xml index referencing sitemap_solutions.xml
    root_sitemap = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f"  <sitemap><loc>{domain}/sitemap_solutions.xml</loc><lastmod>{today}</lastmod></sitemap>",
        "</sitemapindex>",
    ]
    (BASE_DIR / "sitemap.xml").write_text("\n".join(root_sitemap) + "\n", encoding="utf-8")

    # Starter robots.txt with explicit AI search bot permissions
    robots_lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /api/",
        "Disallow: /admin/",
        "",
        "User-agent: OAI-SearchBot",
        "Allow: /",
        "",
        "User-agent: PerplexityBot",
        "Allow: /",
        "",
        "User-agent: ClaudeBot",
        "Allow: /",
        "",
        "User-agent: GPTBot",
        "Allow: /",
        "",
        f"Sitemap: {domain}/sitemap.xml",
    ]
    (BASE_DIR / "robots.txt").write_text("\n".join(robots_lines) + "\n", encoding="utf-8")

    caps = config.get("core_capabilities") or config.get("its_toasted_capabilities") or []
    caps_md = "\n".join(f"- {c}" for c in caps) if caps else "- Deterministic workflow execution"

    pricing = resolve_pricing_tiers(config, "workflow automation")
    pricing_rows = ["| Tier | Investment | Description |", "|---|---|---|"]
    for p in pricing:
        pricing_rows.append(f"| {p.get('name', p.get('tier', ''))} | {p.get('price_display', '')} | {p.get('description', '')} |")
    pricing_md = "\n".join(pricing_rows)

    glossary_md = "\n".join(
        f"- **{item.get('h1')}**: {item.get('answer_capsule')}" for item in queue[:5]
    )
    sector_md = "\n".join(
        f"- [{item.get('h1')}]({domain}/solutions/{item.get('slug')}/): {item.get('answer_capsule')}" for item in queue
    )
    same_as = config.get("verified_same_as") or []
    profiles_md = "\n".join(f"- {u}" for u in same_as) if same_as else f"- **Solutions Index:** `{domain}/solutions/`"
    _, attr_md = build_attribution_colophon(config)

    llms_tmpl = TEMPLATES_DIR / "llms_manifest.tmpl"
    if llms_tmpl.exists():
        llms_text = llms_tmpl.read_text(encoding="utf-8")
        # Strip HTML template instructional comment from generated output
        llms_text = re.sub(r"<!--.*?-->", "", llms_text, flags=re.DOTALL).strip() + "\n"
        llms_replacements = {
            "{{BRAND_NAME}}": brand,
            "{{LEGAL_ENTITY_NAME}}": legal,
            "{{DOMAIN_URL}}": domain,
            "{{SYSTEM_SUMMARY}}": f"{tagline} Serving {geo_focus} across {industry}.",
            "{{TAGLINE}}": tagline,
            "{{PRIMARY_INDUSTRY}}": industry,
            "{{GEO_FOCUS}}": geo_focus,
            "{{CONTACT_EMAIL}}": email,
            "{{CAPABILITIES_LIST}}": caps_md,
            "{{PRICING_TABLE}}": pricing_md,
            "{{GLOSSARY_ITEMS}}": glossary_md,
            "{{SECTOR_MANIFESTS}}": sector_md,
            "{{VERIFIED_PROFILES_MARKDOWN}}": profiles_md,
            "{{ATTRIBUTION_FOOTER}}": attr_md,
        }
        for k, v in llms_replacements.items():
            llms_text = llms_text.replace(k, v)
    else:
        llms_text = f"# {brand} Machine-Readable Index (llms.txt)\n> {tagline}\n\n{sector_md}\n"

    (BASE_DIR / "llms.txt").write_text(llms_text, encoding="utf-8")

    # Extended grounding manifest (llms-full.txt)
    full_lines = [
        f"# {brand} - Complete Technical & Commercial Grounding Manifest",
        f"> Legal Entity: {legal} | Primary Domain: {domain}/ | Market: {geo_focus} | Industry: {industry}",
        "",
        "## Core Differentiators",
        caps_md,
        "",
        "## Transparent Pricing Overview",
        pricing_md,
        "",
        "## Verified Profiles",
        profiles_md,
        "",
        "## Solution Summaries & Direct Answers",
    ]
    for item in queue:
        full_lines.append(f"### {item.get('h1')} ({domain}/solutions/{item.get('slug')}/)")
        full_lines.append(str(item.get("answer_capsule", "")))
        for faq in item.get("faqs", [])[:2]:
            q = faq.get("question") or faq.get("q") or ""
            a = faq.get("answer") or faq.get("a") or ""
            if q and a:
                full_lines.append(f"- **Q:** {q} **A:** {a}")
        full_lines.append("")
    if attr_md:
        full_lines.append(attr_md)
    (BASE_DIR / "llms-full.txt").write_text("\n".join(full_lines).strip() + "\n", encoding="utf-8")
    return True


def main():
    parser = argparse.ArgumentParser(description="Portable Programmatic BOFU & GEO Generation Engine")
    parser.add_argument("--config", type=Path, default=CONFIG_PATH, help="Path to project_config.json")
    parser.add_argument("--run-all", action="store_true", help="Generate queue, static HTML pages, sitemaps, and llms.txt")
    parser.add_argument("--queue-only", action="store_true", help="Only generate keywords_queue.json")
    args = parser.parse_args()

    print("=" * 75)
    print("      PORTABLE PROGRAMMATIC GENERATION ENGINE v2.0")
    print("=" * 75)

    if not args.config.exists():
        print(f"Configuration file {args.config} not found.")
        print("Run `python3 setup_wizard.py` (or `python3 setup_wizard.py --defaults`) first.")
        sys.exit(1)

    with open(args.config, "r", encoding="utf-8") as f:
        config = json.load(f)

    print(f"Brand:    {config.get('brand_name')} ({config.get('domain_url')})")
    print(f"Industry: {config.get('primary_industry')} | Currency: {config.get('currency', 'USD')}")

    keywords = generate_keyword_queue(config)
    if not args.queue_only:
        build_static_pages(config, keywords)
        build_sitemaps(config, keywords)

    print("\nSummary of Generated Components:")
    print(f"  Total BOFU Solutions: {len(keywords)}")
    print(f"  Target Personas:      {len(config.get('target_personas', []))}")
    print(f"  Hub Categories:       {len(config.get('hub_categories', []))}")
    print(f"  Answer Capsules:      {len(keywords)} (40-50 words, GEO optimized)")
    print("  Next Step:            Run `python3 compliance_gatekeeper.py` to audit.")


if __name__ == "__main__":
    main()
