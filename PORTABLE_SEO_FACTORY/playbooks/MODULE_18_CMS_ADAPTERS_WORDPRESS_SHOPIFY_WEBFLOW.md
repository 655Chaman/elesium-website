# MODULE 18: Traditional CMS & No-Code Deployment Adapters (WordPress, Shopify, Webflow)

> **Purpose:** Not every agency client runs a Next.js, Astro, or static Git repository. Use this guide when deploying **PORTABLE_SEO_FACTORY** outputs (Scorecard fixes, Compact BOFU pages, verified JSON-LD `@graph`, `robots.txt`, `llms.txt`, Edge Markdown routing, and `<iframe>` calculators) into **WordPress, Shopify, or Webflow**.
> **Attribution Note:** Standard-license footer/credits remain visible and consented per `LICENSE_AND_ATTRIBUTION.md` regardless of CMS; switch `attribution_mode` to `white_label` inside `project_config.json` only under an active White-Label License.

---

## Pre-Deployment Checklist (All CMS Platforms)
Before uploading generated assets into a CMS:
1. Run `python3 audit_scorecard.py` + `python3 brutal_site_grader.py` against the live staging/production URL or exported theme.
2. Run `python3 verify_schema_integrity.py` and `python3 engines/geo_anti_slop_sanitizer.py --strict` on the HTML/JSON-LD payloads inside `PORTABLE_SEO_FACTORY/generated_pages/`.
3. Decide whether **trailing slashes (`/path/`)** or **no trailing slashes** is the CMS's native canonical format — keep `project_config.json`, internal links, XML sitemaps, and `<link rel="canonical">` 100% uniform so zero `Page with redirect` or `Duplicate without user-selected canonical` errors trigger in Google Search Console.

---

## 1. WordPress Adapter Playbook

WordPress powers ~40%+ of agency client sites and frequently suffers from duplicate SEO plugin schema (`Yoast` + `RankMath` + Elementor widgets emitting conflicting `Organization` and `FAQPage` blocks).

### Step-by-Step Deployment
1. **Clean Duplicate Plugin Schema First:**
   - If injecting verified `@graph` schema from `generator_engine.py`, disable overlapping schema outputs on those custom landing pages inside Yoast/RankMath (or map clean fields directly) so each URL has **one** consolidated `@graph`.
2. **Robots & `llms.txt`:**
   - Upload generated `llms.txt` and `llms-full.txt` directly to the WordPress document root via SFTP/File Manager (`/public_html/llms.txt`) OR configure a clean lightweight virtual-file handler plugin / Cloudflare Worker rule so `https://client.com/llms.txt` returns `200 OK` (`text/plain; charset=utf-8`).
   - Edit WordPress `robots.txt` via Yoast/RankMath Tools or static root file to explicitly allow `OAI-SearchBot`, `GPTBot`, `PerplexityBot`, `ClaudeBot`, `Googlebot`, and `Google-Extended` while disallowing `/wp-admin/` (keeping `/wp-admin/admin-ajax.php` accessible) and `?s=` internal search traps.
3. **Compact BOFU Landing Pages (`generated_pages/solutions/<slug>/index.html`):**
   - Publish each page at `/solutions/<slug>/` using a lightweight block template or custom CPT (avoid heavy multi-megabyte page-builder wrappers that blow the 14.6KB TCP initial window).
   - Paste the validated `<script type="application/ld+json">` `@graph` block into a per-page header snippet (`WPCode` or ACF field) rather than the body editor (WordPress `wpautop` can corrupt quotes inside raw `<script>` tags pasted into classic visual editors).
4. **Embeddable Calculators (`calculators/*.html`):**
   - Host clean standalone HTML widgets under `/tools-static/<calc>.html` and embed into WordPress pages with an explicit-height `<iframe>` (`width="100%" height="640" loading="lazy"`) + static visible attribution caption below when `standard_credit` applies.

---

## 2. Shopify Adapter Playbook

Shopify enforces strict URL prefixes (`/pages/`, `/products/`, `/collections/`, `/blogs/`) and does **not** let merchants upload arbitrary root files like `/llms.txt` directly into the theme root without redirects or an edge proxy.

### Step-by-Step Deployment
1. **Host `/llms.txt` & AI Crawler Markdown Routing Cleanly:**
   - **Recommended:** Place Cloudflare (Orange Cloud) in front of the custom domain and attach `examples/cloudflare_worker_crawler_router.js` (`routes: client.com/llms.txt`, `client.com/llms-full.txt`, and `Accept: text/markdown` negotiation).
   - **No-Cloudflare Fallback:** Upload `llms.txt` under **Content -> Files** (`cdn.shopify.com/...`) and add a clean **URL Redirect** (`Content -> Menus -> URL Redirects`) from `/llms.txt` to the hosted file (verify with `curl -IL https://client.com/llms.txt` that crawlers follow cleanly).
2. **Prevent Theme JSON-LD Duplication (`layout/theme.liquid`):**
   - Audit existing `sections/main-product.liquid` and `snippets/` for broken `AggregateRating` when product review counts = `0`. Strip empty review schema blocks before adding custom `Service` / `FAQPage` schema.
   - Inject page-specific JSON-LD inside `theme.liquid` conditioned cleanly on `{% if page.handle == '...' %}`.
3. **BOFU Compact Pages (`/pages/solutions-...`) & Faceted Crawl Traps:**
   - Use Shopify **Navigation / Collection Filters** carefully: prevent `?sort_by=`, `?filter.`, and `?variant=` crawl bloat via canonical tags pointing to the clean collection URL (`canonical_url` in `theme.liquid`) and disallowing `?sort_by=` / `/*+*` filter tag chains in `robots.txt.liquid` (`templates/robots.txt.liquid`).
4. **Calculators (`calculators/`):**
   - Create a dedicated blank alternate template (`templates/page.calculator.liquid` with `{% layout none %}` if standalone embed needed, or clean container) or upload calculator assets to theme `assets/` and link cleanly with fixed container height (`CLS = 0.000`).

---

## 3. Webflow Adapter Playbook

Webflow generates clean static HTML and supports per-page `<head>` custom code, making it fast to achieve high CWV scores once image dimensions and bloat scripts are controlled.

### Step-by-Step Deployment
1. **`robots.txt` & `/llms.txt`:**
   - Paste the AI-crawler-friendly `robots.txt` directly in **Site Settings -> SEO -> Indexing -> robots.txt**.
   - Upload `llms.txt` and `llms-full.txt` via **Webflow Assets** OR host via Cloudflare Worker in front of your custom domain at `/llms.txt` (preferred so `/llms.txt` serves with `200 OK` and `text/plain` directly at the apex without a redirect). Note: Webflow Enterprise also supports native custom `llms.txt` upload in SEO settings.
2. **Compact BOFU Collection (`Solutions` CMS Collection):**
   - Map `project_config.json` fields directly into Webflow CMS Collection fields: `Exact Keyword (Name)`, `Slug (/solutions/:slug)`, `Meta Title`, `Meta Description`, `45w Answer Capsule (Plain Text)`, `Problem Statement`, `Pricing JSON/RichText`, `Not-For-You Bullets`, `FAQ Pairs`.
   - Inject validated JSON-LD `@graph` cleanly in **Page Settings -> Custom Code -> Inside `<head>` tag** using Webflow's CMS `+ Add Field` bindings (escape JSON strings properly).
   - **Trailing Slash Discipline:** Keep Webflow's default non-trailing or trailing convention consistent across `canonical`, `sitemap.xml`, and JSON-LD `@id` so zero redirect hops occur!
3. **CWV & Attribution:**
   - Set explicit width/height and WebP/AVIF on every hero asset, defer third-party analytics (`Gtag`, Meta Pixel) until interaction or after load, and add the visible credit line in the shared Footer Symbol when `attribution_mode` is `standard_credit`.
