# MODULE 13: Core Update Survival & Google Search Console (GSC) Recovery Runbook

> **Coverage:** Nov/Dec 2026 Google Core Update Lessons, All 18 Critical GSC Notification Remediations, Crawl Budget Hygiene, Faceted PRG Navigation, Zero-Drop Migrations, and Toxic Disavow Safety.
> **Companion Scripts:** `verify_schema_integrity.py`, `engines/faceted_navigation_engine.py`, `engines/server_log_auditor.py`, `engines/toxic_backlink_and_detox.py`, `brutal_site_grader.py`.

---

## 1. Core Update Survival Principles (Post-2024–2026 Updates)

When organic impressions drop or plateau during a Google Core Update, 80% of sites are not penalized by an external "algorithm quirk"—they are leaking crawl budget, sending contradictory canonical signals, indexing half-finished stub pages, or declaring uncorroborated structured data claims.

### Non-Negotiable Core Update Checklist
1. **Kill Scaled / Thin Stub Pages Before Indexing:** Never publish thin pages with "Coming soon", `TBD`, template tokens (`{{...}}`), or < 250 unique words into `sitemap.xml`.
2. **Stub Pruning Rule (`noindex, follow`, NO Self-Canonical):** When an incomplete page must remain accessible via a URL, add `<meta name="robots" content="noindex, follow">` AND strip `<link rel="canonical">` so Google does not receive conflicting indexation hints, and remove the URL from every XML sitemap.
3. **Eliminate Unbacked Claims & Fake Schema:** Never emit `aggregateRating`, `Review`, certifications, or customer logos without real on-page evidence or verifiable external sources.
4. **No Fake `VideoObject` Wrappers:** Never embed placeholder YouTube URLs or declare `VideoObject` JSON-LD unless a real playable video with verified `thumbnailUrl`, `uploadDate`, `contentUrl`/`embedUrl`, and non-overlapping `Clip` `startOffset`/`endOffset` exists on the route.
5. **Single Trailing-Slash URL Truth:** Choose `/path/` (trailing slash with `path/index.html`) across `<link rel="canonical">`, `sitemap.xml`, internal `<a href>`, and `BreadcrumbList` `@id`. Eliminate dual `.html` + `/` sibling URLs.

---

## 2. All 18 GSC Notifications & Exact Remediation Playbook

| # | GSC Alert / Status | Root Cause Observed in Production | Exact Fix to Deploy |
|---|---|---|---|
| 1 | **Blocked by `robots.txt`** | Utility `/embed/` or `/api/` routes were linked cleanly or submitted while `robots.txt` disallowed `/embed/` | Only disallow non-SEO endpoints (`/api/`, `/admin/`); add `rel="nofollow"` or `<meta name="robots" content="noindex, follow">` on `/embed/` widgets instead of `robots.txt` blocks when crawlers follow external embed links |
| 2 | **Review has multiple aggregate ratings** | Multiple `AggregateRating` nodes inside `Organization`/`Service` or unbacked `ratingCount` copied across pages | Keep max one verified `AggregateRating` tied cleanly to real `Review` items, or remove `aggregateRating` completely if unverified |
| 3 | **Duplicate without user-selected canonical** | Both `/solutions/slug.html` and `/solutions/slug/` resolve `200 OK`, or canonical omits trailing slash | Normalize all output to `<slug>/index.html`, set `<link rel="canonical" href=".../solutions/slug/">`, and enforce consistent trailing slashes in internal links and sitemaps |
| 4 | **Not found (404)** | Frontend client beacons or stale routes (`POST /api/telemetry/dwell`, deleted `/en/`, old `.html` slugs) hit `404` | Remove dead telemetry `fetch()` calls, delete broken internal links, emit 301 redirects for legacy high-value slugs, and purge dead URLs from sitemaps |
| 5 | **Sitemap could not be read / dead child sitemap** | `sitemap.xml` referenced a stale/empty `sitemap-videos.xml` or nonexistent child file | Split cleanly into active child sitemaps (`sitemap-core.xml`, `sitemap-solutions.xml`), validate well-formed XML, and remove dead child entries |
| 6 | **Soft 404** | Empty SPA shell (`<div id="root"></div>`) or stub page with < 200 words returns HTTP 200 | Pre-render real HTML per route via SSG (`vite-ssg`, Next/Astro SSG) or serve real `404` status for unknown slugs |
| 7 | **Crawled - currently not indexed** | Boilerplate programmatic permutations sharing > 55% n-gram copy (`scaledContentAbuse`) or zero internal links | Enforce Jaccard overlap < 0.55 (`compliance_gatekeeper.py`), add unique case studies/FAQ depth, and raise in-degree >= 3 via `internal_link_mesh_optimizer.py` |
| 8 | **Discovered - currently not indexed** | Crawl budget exhausted on low-value filter/UTM/parameter URLs or orphaned solution directories | Inspect logs (`engines/server_log_auditor.py`), block/noindex low-value parameters, link hubs within <= 2 clicks from home |
| 9 | **Alternate page with proper canonical tag** | Utility variants (`/es/`, `?utm_source=`, `.md` views) without clean canonical separation | Normal for intentional variants; ensure primary HTML pages don't accidentally canonicalize to the homepage `/` |
| 10 | **Page with redirect** | Internal `<a href>` or `sitemap.xml` lists non-trailing or `http://` URLs that 301-redirect | Update every internal link and sitemap `<loc>` directly to the final `https://.../path/` destination (zero redirect hops) |
| 11 | **Redirect error / chain** | Multi-hop trailing-slash + HTTP-to-HTTPS + apex-to-www loops on CDN/Edge | Consolidate edge redirect rules into a single canonical hop (`engines/zero_drop` migration checklist) |
| 12 | **Blocked due to unauthorized request (401/403)** | CDN WAF/Bot Fight Mode challenging `Googlebot` or `OAI-SearchBot` on static routes | Whitelist verified search crawler ASNs / user agents in Cloudflare WAF and disable challenge interstitials on public HTML |
| 13 | **Structured data unparsable / Duplicate keys** | Trailing commas, duplicate `"name"` / `"@context"`, or unescaped quotes in JSON-LD | Run `python3 PORTABLE_SEO_FACTORY/verify_schema_integrity.py` in CI to fail builds on any AST defect |
| 14 | **Duplicate `FAQPage` nodes** | Multiple `<script type="application/ld+json">` blocks each emitting a separate `FAQPage` | Merge all page entities into a single `@graph` array with at most one `FAQPage` per URL |
| 15 | **Profile / Organization entity conflation** | `/about/` organization page sharing identical copy and canonical metadata with founder bio / homepage | Give `/about/` distinct `AboutPage` + `Organization` `@id`, separate from `Person` founder bio (`founder_url`) |
| 16 | **Broken `sameAs` links in Organization schema** | Dead, 404, or uncreated social handles hardcoded in `sameAs` arrays | Audit every `sameAs` URL (`200 OK` check); remove uncreated handles until actually claimed live |
| 17 | **Deprecated Google Ping / IndexNow confusion** | Expecting `api.indexnow.org` or legacy `/ping?sitemap=` to force Google instant indexing | **Fact:** Google does NOT support IndexNow and retired sitemap `/ping`. Use `portable_instant_indexer.py` for Bing/Yandex/AI crawlers, and use Search Console Sitemaps + URL Inspection API for Google |
| 18 | **Server errors (5xx) under crawl burst** | Slow origin SSR endpoints timing out during Googlebot / AI bot bursts | Pre-render to static edge CDN HTML, enable stale-while-revalidate caching, and offload AI markdown negotiation to Cloudflare Workers |

---

## 3. Advanced Technical Operations (`engines/`)

### A. Server Log & Parameter Crawl Budget Audit (`engines/server_log_auditor.py`)
Charles Taylor / Technical SEO standard for medium-to-large sites:
- Measure **Googlebot hit concentration** on 2xx canonical URLs vs 3xx/4xx/5xx & parameterized `?sort=`, `?filter=`, `?utm_` URLs.
- Rule of thumb: If > 15% of Googlebot hits hit 404s, redirect chains, or unfiltered query parameters, fix those internal links/headers before creating new pages.

### B. Faceted Navigation Post-Redirect-Get (PRG) (`engines/faceted_navigation_engine.py`)
- Multi-filter combinations (e.g. `?industry=bfsi&city=nyc&sort=price`) create infinite crawl traps.
- Allow **indexable static landing hubs** ONLY for curated high-demand 1-facet / 2-facet permutations (`/solutions/<cap>-for-<persona>/`).
- Keep combinatoric interactive filters client-side or POST-routed (PRG) with `noindex, follow`.

### C. Zero-Drop Domain / URL Migration Checklist
1. Extract 100% of indexed URLs from GSC + live sitemap + backlinks (`<domain>/...`).
2. Build exact 1:1 301 map (no mass-redirecting deep interior articles to `/`).
3. Update internal `<a href>`, `<link rel="canonical">`, JSON-LD `@id`, and `sitemap.xml` before switchover.
4. Keep old XML sitemap alive briefly OR submit both old/new sitemaps during transition so Google processes 301 signals cleanly.
5. Run GSC Change of Address / `Validate Fix` and monitor 404 telemetry daily for 30 days.

### D. Toxic Backlink Disavow Safeguard (`engines/toxic_backlink_and_detox.py`)
- **Critical Disavow Warning:** Uploading a new `disavow.txt` to Google **COMPLETELY REPLACES** the prior disavow list.
- Always **download the existing disavow file first**, merge new confirmed spam domains/URLs (never disavow legitimate sites just because of an arbitrary third-party "toxicity score"), deduplicate, and upload the merged superset.
- Google's systems ignore most ordinary low-quality links automatically; reserve disavow strictly for confirmed manual-action risk or obvious paid link networks.

---

## 4. Founder / Manual GSC Recovery Workflow
After pushing technical fixes live:
1. Open Google Search Console -> **Sitemaps**: confirm the clean child sitemaps load `Success` with accurate URL counts and no dead sitemaps.
2. Open **Indexing -> Pages**: click **Validate Fix** on `Blocked by robots.txt`, `Duplicate without user-selected canonical`, and `Not found (404)` after confirming live `200 OK` headers.
3. Open **Enhancements -> Review snippets**: click **Validate Fix** once unbacked `AggregateRating` nodes are removed.
4. Use **URL Inspection -> Request Indexing** on your homepage, `/about/`, `/solutions/`, and top 5 highest-margin commercial pages.
5. Monitor daily indexation & impressions over 2–6 weeks rather than making panic edits mid-recrawl.
