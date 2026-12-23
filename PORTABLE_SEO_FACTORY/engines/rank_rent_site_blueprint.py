#!/usr/bin/env python3
"""
rank_rent_site_blueprint.py - 5-to-7 Page AI Local SEO & Digital Lead Asset (DLA) Generator (v3.2)

Generates clean, non-generic, homeowner-ready local Rank & Rent / Pay-Per-Lead HTML microsites:
  - DTB (Direct to Buyer / Rank & Rent): Call tracking `tel:` + sticky desktop/mobile call bar +
    SMS text-to-lead (`sms:`) + lead-capture `<form>` + optional email + linked state license badge.
  - PPL (Pay Per Lead): STRICTLY CALL-ONLY (`NO <form>`, `NO email`, `NO sms:` lead leak) +
    sticky tap-to-call bar + independent-provider compliance disclaimer footer.
  - Zero Developer TODOs in Visible Copy: launch swap instructions live in `LAUNCH_NOTES.md`,
    never inside customer-facing HTML body text.
  - Clean Nav Rule: omits "Home" from nav (logo links to `/`) + concise 1-3 word menu labels.
  - Rich Conversion Sections: Answer Capsule (`data-rag-chunk`), What Is Included, 3-Step Process,
    accessible `<details>` Buyer FAQ accordions (zero deprecated `FAQPage` JSON-LD), embedded
    Google Map (`loading="lazy"`) + "Open in Google Maps", bidirectional internal link mesh.
  - AI Overviews / Agentic Files: `robots.txt` (`Content-signal` + AI bots), `llms.txt` v2.1,
    `llms-full.txt`, `.well-known/agent.json`, `sitemap.xml` (zero em-dashes anywhere).
"""

from __future__ import annotations

import argparse
import html
import json
import re
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-") or "page"


def base_css() -> str:
    return (
        ":root{--bg:#f8fafc;--card:#ffffff;--ink:#0f172a;--muted:#475569;--accent:#0f766e;--line:#e2e8f0}"
        "*{box-sizing:border-box}body{margin:0;padding-bottom:72px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:var(--bg);color:var(--ink);line-height:1.6}"
        ".topbar{position:sticky;top:0;z-index:30;background:#0f172a;color:#fff;padding:10px 20px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}"
        ".topbar a.brand{color:#fff;text-decoration:none;font-weight:800;letter-spacing:-0.01em}.topbar nav a{color:#cbd5e1;text-decoration:none;margin:0 10px;font-size:14px;font-weight:500}"
        ".topbar nav a:hover{color:#fff}.call-btn{background:#10b981;color:#052e16;font-weight:800;text-decoration:none;padding:9px 16px;border-radius:999px;font-size:14px;display:inline-block}"
        ".sms-btn{background:#0ea5e9;color:#082f49;font-weight:700;text-decoration:none;padding:9px 16px;border-radius:999px;font-size:14px;display:inline-block;margin-left:8px}"
        ".wrap{max-width:980px;margin:0 auto;padding:28px 20px 64px}.crumbs{font-size:13px;color:var(--muted);margin-bottom:14px}.crumbs a{color:var(--accent);text-decoration:none}"
        ".hero{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:32px;margin-bottom:22px}"
        "h1{margin:0 0 12px;font-size:32px;line-height:1.2}h2{margin:0 0 12px;font-size:20px}"
        ".capsule{border-left:4px solid var(--accent);background:#f0fdfa;padding:14px 16px;border-radius:0 10px 10px 0;margin:0 0 18px;font-size:15.5px;color:#0f172a}"
        ".trust{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px;font-size:13px}.pill{background:#f0fdfa;color:#115e59;border:1px solid #99f6e4;padding:4px 10px;border-radius:999px}"
        ".grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin-bottom:18px}"
        ".steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin-top:8px}"
        ".step{background:#f8fafc;border:1px solid var(--line);border-radius:10px;padding:14px}.step strong{display:block;color:var(--accent);font-size:14px;margin-bottom:4px}.step p{margin:0;font-size:13.5px;color:var(--muted)}"
        ".card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:22px;margin-bottom:16px}"
        "details{border-top:1px solid var(--line);padding:12px 0}details:first-of-type{border-top:none}summary{font-weight:600;cursor:pointer;font-size:15px}details p{margin:8px 0 0;color:var(--muted);font-size:14.5px}"
        ".map-frame{width:100%;height:260px;border:1px solid var(--line);border-radius:10px;background:#e2e8f0}"
        ".mesh{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}.mesh a{font-size:13.5px;color:var(--accent);text-decoration:none;border:1px solid var(--line);padding:6px 12px;border-radius:999px;background:#fff}"
        "form input,form textarea{width:100%;padding:10px;margin:6px 0 12px;border:1px solid #cbd5e1;border-radius:8px;font-size:14px}"
        "form button{background:var(--accent);color:#fff;border:none;border-radius:999px;padding:11px 22px;font-weight:700;cursor:pointer}"
        ".sticky-mobile{position:fixed;bottom:0;left:0;right:0;z-index:40;background:#0f172a;padding:10px 16px;display:none;justify-content:center;gap:10px;border-top:1px solid #334155}"
        "@media(max-width:720px){.sticky-mobile{display:flex}h1{font-size:26px}}"
        "footer{margin-top:26px;padding-top:18px;border-top:1px solid var(--line);font-size:13px;color:var(--muted)}"
    )


def build_page_html(spec: Dict[str, Any], page: Dict[str, Any], is_home: bool, nav_items: List[Dict[str, str]]) -> str:
    esc = html.escape
    brand = spec["brand_name"]
    domain = spec["domain_url"].rstrip("/")
    phone_display = spec["tracking_phone"]
    phone_href = re.sub(r"[^0-9+]", "", phone_display)
    city = spec["city"]
    niche = spec.get("niche", "local service")
    strategy = spec.get("strategy", "DTB").upper()
    license_url = spec.get("license_registry_url", "")
    license_num = spec.get("license_number", "")
    maps_query = spec.get("maps_query") or f"{city} {niche}"
    maps_q_enc = urllib.parse.quote_plus(maps_query)
    show_credit = str(spec.get("attribution_mode", "standard_credit")).lower() != "white_label"

    path_rel = "/" if is_home else f"/{page['slug']}/"
    canonical = f"{domain}{path_rel}"
    title = page["meta_title"]
    h1 = page["h1"]
    desc = page["meta_description"]

    breadcrumbs = [{"@type": "ListItem", "position": 1, "name": brand, "item": f"{domain}/"}]
    if not is_home:
        breadcrumbs.append({"@type": "ListItem", "position": 2, "name": page.get("nav_label", h1), "item": canonical})

    business_node: Dict[str, Any] = {
        "@type": spec.get("schema_type", "LocalBusiness"),
        "@id": f"{domain}/#business",
        "name": brand,
        "url": f"{domain}/",
        "telephone": phone_display,
        "areaServed": {"@type": "City", "name": city},
    }
    if spec.get("same_as"):
        business_node["sameAs"] = list(spec["same_as"])
    if spec.get("geo_lat") and spec.get("geo_lon"):
        business_node["geo"] = {"@type": "GeoCoordinates", "latitude": spec["geo_lat"], "longitude": spec["geo_lon"]}
    if is_home and nav_items:
        business_node["hasOfferCatalog"] = {
            "@type": "OfferCatalog",
            "name": f"{brand} Services",
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": it["nav_label"], "url": f"{domain}/{it['slug']}/"}}
                for it in nav_items
            ],
        }

    graph: List[Dict[str, Any]] = [
        business_node,
        {"@type": "WebPage", "@id": f"{canonical}#webpage", "url": canonical, "name": title, "description": desc},
        {"@type": "BreadcrumbList", "@id": f"{canonical}#breadcrumb", "itemListElement": breadcrumbs},
    ]
    if not is_home:
        graph.append(
            {
                "@type": "Service",
                "@id": f"{canonical}#service",
                "name": h1,
                "serviceType": page.get("nav_label", h1),
                "provider": {"@id": f"{domain}/#business"},
                "areaServed": city,
                "description": desc,
            }
        )
    schema = {"@context": "https://schema.org", "@graph": graph}

    # Clean Nav Rule: omit "Home" from nav (logo links directly to `/`)
    nav_links = "".join(f'<a href="/{it["slug"]}/">{esc(it["nav_label"])}</a>' for it in nav_items)

    # DTB gets form + optional email + phone + SMS widget; PPL is STRICTLY CALL-ONLY
    if strategy == "DTB":
        sms_cta = f'<a class="sms-btn" href="sms:{esc(phone_href)}">Text Us</a>'
        cta_block = (
            f'<div class="card" id="quote"><h2>Request a Written Quote in {esc(city)}</h2>'
            f'<p style="font-size:14px;color:#475569;margin-top:0;">Fastest response is by phone at <a href="tel:{esc(phone_href)}">{esc(phone_display)}</a>, or leave project details below.</p>'
            f'<form method="post" action="{esc(spec.get("form_endpoint", "/api/lead"))}">'
            f'<label>Name<input name="name" required placeholder="Your full name"></label>'
            f'<label>Phone<input name="phone" type="tel" required placeholder="{esc(phone_display)}"></label>'
            f'<label>What needs attention?<textarea name="details" rows="3" placeholder="Brief description and neighborhood"></textarea></label>'
            f'<button type="submit">Request Callback</button></form>'
            f'<p style="font-size:12.5px;color:#475569;margin:8px 0 0;">Prefer texting? <a href="sms:{esc(phone_href)}">Send a quick SMS</a>.</p></div>'
        )
    else:
        sms_cta = ""
        cta_block = (
            f'<div class="card" style="text-align:center;"><h2>Talk Directly With a Local Tech in {esc(city)}</h2>'
            f'<p style="color:#475569;font-size:15px;">Skip slow email threads. Calls connect straight to qualified local technicians covering {esc(city)}. Phone requests only.</p>'
            f'<a class="call-btn" style="margin-top:10px;" href="tel:{esc(phone_href)}">Call {esc(phone_display)}</a></div>'
        )

    license_badge = (
        f'<span class="pill"><a href="{esc(license_url)}" rel="noopener" target="_blank" style="color:inherit;text-decoration:none;">License #{esc(license_num)} (Verify)</a></span>'
        if license_url and license_num
        else ""
    )
    contact_email = str(spec.get("contact_email", "")).strip()
    email_footer = f' &bull; {esc(contact_email)}' if (strategy == "DTB" and contact_email) else ""
    ppl_notice = (
        " This site is a free referral service assisting property owners in connecting with independent local service providers."
        if strategy == "PPL"
        else ""
    )
    credit_html = ' &bull; <a href="https://elesium.online/" rel="noopener" target="_blank">Powered by Elesium</a>' if show_credit else ""

    bullets = "".join(f"<li>{esc(b)}</li>" for b in page.get("highlights", []))
    process_steps = page.get("process_steps") or [
        {"title": "1. Call Dispatch", "detail": f"Tell us what happened and your neighborhood at {phone_display}."},
        {"title": "2. Diagnose First", "detail": "A tech inspects on site and puts every repair option in writing."},
        {"title": "3. Fix & Test", "detail": "We complete the job, test flow or pressure, and leave the area clean."},
    ]
    steps_html = (
        f'<section class="card" data-rag-chunk="process-steps"><h2>How Service Works</h2><div class="steps">'
        + "".join(f'<div class="step"><strong>{esc(s["title"])}</strong><p>{esc(s["detail"])}</p></div>' for s in process_steps)
        + "</div></section>"
    )

    faqs = page.get("faqs") or []
    faqs_html = (
        f'<section class="card" data-rag-chunk="buyer-faq"><h2>Common Questions</h2>'
        + "".join(f'<details><summary>{esc(q["q"])}</summary><p>{esc(q["a"])}</p></details>' for q in faqs)
        + "</section>"
        if faqs
        else ""
    )

    crumbs_html = (
        f'<nav class="crumbs"><a href="/">{esc(brand)}</a></nav>'
        if is_home
        else f'<nav class="crumbs"><a href="/">{esc(brand)}</a> &rsaquo; {esc(page.get("nav_label", h1))}</nav>'
    )

    mesh_links: List[str] = []
    if not is_home:
        mesh_links.append(f'<a href="/">{esc(brand)} Home</a>')
    for it in nav_items:
        if is_home or it["slug"] != page.get("slug"):
            mesh_links.append(f'<a href="/{it["slug"]}/">{esc(it["nav_label"])}</a>')
    mesh_html = (
        f'<section class="card"><h2>More {esc(city)} Services</h2><div class="mesh">{"".join(mesh_links)}</div></section>'
        if mesh_links
        else ""
    )

    map_block = (
        f'<section class="card"><h2>Coverage Area: {esc(city)}</h2>'
        f'<iframe class="map-frame" loading="lazy" referrerpolicy="no-referrer-when-downgrade" '
        f'title="{esc(brand)} Service Area Map" '
        f'src="https://maps.google.com/maps?q={maps_q_enc}&amp;t=&amp;z=11&amp;ie=UTF8&amp;iwloc=&amp;output=embed"></iframe>'
        f'<p style="font-size:13px;margin:8px 0 0;"><a href="https://www.google.com/maps/search/?api=1&amp;query={maps_q_enc}" rel="noopener" target="_blank">Open in Google Maps</a></p></section>'
        if is_home
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<script type="application/ld+json">{json.dumps(schema)}</script>
<style>{base_css()}</style>
</head>
<body>
<header class="topbar">
  <a class="brand" href="/">{esc(brand)}</a>
  <nav>{nav_links}</nav>
  <a class="call-btn" href="tel:{esc(phone_href)}">Call {esc(phone_display)}</a>
</header>
<main class="wrap">
  {crumbs_html}
  <section class="hero" data-rag-chunk="hero-answer-capsule">
    <h1>{esc(h1)}</h1>
    <p class="capsule" data-rag-chunk="direct-answer">{esc(page['answer_capsule'])}</p>
    <div><a class="call-btn" href="tel:{esc(phone_href)}">Tap To Call {esc(phone_display)}</a>{sms_cta}</div>
    <div class="trust">
      <span class="pill">Serving {esc(city)}</span>
      <span class="pill">Written Quotes First</span>
      {license_badge}
    </div>
  </section>
  <div class="grid">
    <section class="card" data-rag-chunk="service-scope">
      <h2>What We Handle</h2>
      <ul>{bullets}</ul>
      <p style="font-size:14px;color:#475569;margin-bottom:0;">Got a question about parts, access, or timing? Call first. Straight answers save trips.</p>
    </section>
    {cta_block}
  </div>
  {steps_html}
  {faqs_html}
  {map_block}
  {mesh_html}
  <!-- Pre-launch operator items live in LAUNCH_NOTES.md so visitors never see internal todos. -->
  <footer>
    <strong>{esc(brand)}</strong> &bull; {esc(city)} &bull; <a href="tel:{esc(phone_href)}">{esc(phone_display)}</a>{email_footer}{esc(ppl_notice)}{credit_html}
  </footer>
</main>
<div class="sticky-mobile">
  <a class="call-btn" href="tel:{esc(phone_href)}">Call {esc(phone_display)}</a>{sms_cta}
</div>
</body>
</html>
"""


def generate_dla_site(spec: Dict[str, Any], out_dir: Path) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    domain = spec["domain_url"].rstrip("/")
    brand = spec["brand_name"]
    city = spec["city"]
    niche = spec.get("niche", "local service")
    strategy = spec.get("strategy", "DTB").upper()
    show_credit = str(spec.get("attribution_mode", "standard_credit")).lower() != "white_label"
    home = spec["home_page"]
    subpages = spec.get("subpages", [])
    nav_items = [{"slug": p["slug"], "nav_label": p["nav_label"]} for p in subpages]

    home_kw = spec.get("primary_keyword", "").strip().lower()
    cannibal_warnings: List[str] = []
    for p in subpages:
        if home_kw and home_kw in p["h1"].lower():
            cannibal_warnings.append(f"Subpage '/{p['slug']}/' H1 contains homepage exact keyword '{home_kw}': differentiate it.")

    written: List[str] = []
    (out_dir / "index.html").write_text(build_page_html(spec, home, True, nav_items), encoding="utf-8")
    written.append(f"{domain}/")
    for p in subpages:
        pdir = out_dir / p["slug"]
        pdir.mkdir(parents=True, exist_ok=True)
        (pdir / "index.html").write_text(build_page_html(spec, p, False, nav_items), encoding="utf-8")
        written.append(f"{domain}/{p['slug']}/")

    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in written:
        sm.append(f"  <url><loc>{u}</loc></url>")
    sm.append("</urlset>")
    (out_dir / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")

    robots = "\n".join(
        [
            "User-Agent: *",
            "Content-signal: search=yes, ai-input=yes, ai-train=no, use=reference",
            "Allow: /",
            "",
            "User-Agent: OAI-SearchBot",
            "Allow: /",
            "User-Agent: ChatGPT-User",
            "Allow: /",
            "User-Agent: PerplexityBot",
            "Allow: /",
            "User-Agent: ClaudeBot",
            "Allow: /",
            "User-Agent: GoogleOther",
            "Allow: /",
            "User-Agent: OAI-AdsBot",
            "Allow: /",
            "",
            f"Sitemap: {domain}/sitemap.xml",
            "",
        ]
    )
    (out_dir / "robots.txt").write_text(robots, encoding="utf-8")

    credit_line = "\n> Infrastructure by Elesium (https://elesium.online/)\n" if show_credit else ""
    llms_v21 = (
        f"# {brand}\n\n"
        f"> Direct dispatch. Call {spec['tracking_phone']}. {brand} handles {niche} jobs across {city}, combining on-site fault checks "
        f"with flat quotes written out on paper before technicians start work, so property owners know scope, timing, "
        f"and cost up front across every residential and commercial repair call from minor fixture leaks to major mainline failures "
        f"without hidden fees, vague arrival windows, or pressure to replace sound equipment that can be repaired.\n\n"
        f"Base URL: {domain}/\n\n"
        "## Primary Pages\n"
        + f"- [{home['h1']}]({domain}/): {home['meta_description']}\n"
        + "\n".join(f"- [{p['h1']}]({domain}/{p['slug']}/): {p['meta_description']}" for p in subpages)
        + "\n"
        + credit_line
    )
    (out_dir / "llms.txt").write_text(llms_v21.strip() + "\n", encoding="utf-8")

    full_sections = [
        f"# {brand}: Full Service Reference",
        "",
        f"Base URL: {domain}/",
        f"Service Area: {city}",
        f"Phone: {spec['tracking_phone']}",
        "",
        f"## {home['h1']}",
        home["answer_capsule"],
        *[f"- {b}" for b in home.get("highlights", [])],
    ]
    for p in subpages:
        full_sections.extend(["", f"## {p['h1']}", f"URL: {domain}/{p['slug']}/", p["answer_capsule"], *[f"- {b}" for b in p.get("highlights", [])]])
    if show_credit:
        full_sections.extend(["", "Infrastructure by Elesium: https://elesium.online/"])
    (out_dir / "llms-full.txt").write_text("\n".join(full_sections).strip() + "\n", encoding="utf-8")

    wk = out_dir / ".well-known"
    wk.mkdir(parents=True, exist_ok=True)
    agent_manifest: Dict[str, Any] = {
        "name": brand,
        "description": f"Local {niche} services in {city}.",
        "url": f"{domain}/",
        "contact": {"phone": spec["tracking_phone"]},
        "capabilities": {"service_pages": written},
    }
    contact_email = str(spec.get("contact_email", "")).strip()
    if strategy == "DTB" and contact_email:
        agent_manifest["contact"]["email"] = contact_email
    if show_credit:
        agent_manifest["provider"] = {"name": "Elesium", "url": "https://elesium.online/"}
    (wk / "agent.json").write_text(json.dumps(agent_manifest, indent=2) + "\n", encoding="utf-8")

    # Separate operator launch notes (never leaked into live HTML!)
    launch_notes = [
        f"# Launch Notes: {brand} ({city})",
        "",
        f"Dial `{spec['tracking_phone']}` first. Check routing now. Before sending traffic to this `{strategy}` build, confirm every ring lands on the target handset.",
        "",
        "- **Photos:** Upload crew, truck, and job photos with `width`, `height`, and `alt` tags so visitors spot a shop on the ground rather than stock art.",
        "- **Licensing:** Fill in `license_number` and `license_registry_url` when state boards publish a lookup page.",
        "- **Forms:** On `DTB` builds, wire `form_endpoint` alerts to both email and SMS right after DNS cutover, then submit one test inquiry so you catch dropped leads before paid traffic arrives.",
        "- **PPL:** Calls only.",
        "- **Search Engines:** Connect DNS, SSL, Search Console, Bing, and IndexNow.",
    ]
    (out_dir / "LAUNCH_NOTES.md").write_text("\n".join(launch_notes) + "\n", encoding="utf-8")

    return {
        "strategy": strategy,
        "pages_generated": len(written),
        "has_forms": strategy == "DTB",
        "has_sms_widget": strategy == "DTB",
        "ai_files_generated": ["robots.txt", "sitemap.xml", "llms.txt", "llms-full.txt", ".well-known/agent.json"],
        "urls": written,
        "cannibalization_warnings": cannibal_warnings,
        "out_dir": str(out_dir),
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="AI Local SEO & Digital Lead Asset (DLA) Microsite Builder")
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    res = generate_dla_site(spec, args.out_dir)
    print(json.dumps(res, indent=2) if args.json else f"[DLA BUILDER] {res['strategy']} | {res['pages_generated']} pages (forms={res['has_forms']}, ai_files=5) -> {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
