# Portable SEO Factory — Modular Engines (`engines/`)

Stdlib-first, brand-agnostic CLI modules parameterized via `project_config.json`, explicit JSON/CSV inputs, CLI flags, and environment variables.

## Modules

| Module | Purpose | Key Inputs / Flags |
| :--- | :--- | :--- |
| `geo_anti_slop_sanitizer.py` | 124+ Walker / Growth Scale banned lexicon linter, em-dash (`—`) sanitizer, sentence-length burstiness ($\sigma \ge 8.0$), adjective density ($\le 7.0\%$). | `--dir`, `--audit`, `--fix`, `--strict`, `--json`, `--burstiness-min`, `--adj-max` |
| `kml_map_builder.py` | OGC KML 2.2 generator with driving direction vectors, geodesic radius rings (`5, 10, 25` km default), and rich HTML pin descriptions. | `--config`, `--name`, `--lat`, `--lon`, `--website`, `--phone`, `--cid-url`, `--youtube-url`, `--radii`, `--output` |
| `server_log_auditor.py` | Apache/Nginx Combined & Cloudflare JSON log parser separating Googlebot, AI crawlers (`GPTBot`, `PerplexityBot`, `ClaudeBot`, etc.), and humans; computes Crawl Budget Efficiency Index and emits Nginx disallow rules. | `--log`, `--output`, `--nginx-out`, `--json` |
| `faceted_navigation_engine.py` | Demand-gated 1-facet vs multi-facet PRG/AJAX Nginx rules + `CollectionPage` / `ItemList` / `BreadcrumbList` / `FAQPage` JSON-LD page builder. | `--config`, `--catalog`, `--output-dir`, `--nginx-out`, `--sitemap`, `--min-items`, `--min-demand` |
| `pr_wire_and_entity_engine.py` | Generates `/news/` hub, AP-style articles, `/news/feed.xml` (RSS 2.0), `llms-full.txt`, `entity-graph.json`, `citations.bib`, RDF `.ttl`/`.nt`, and MediaWiki `.wiki` infobox. Optional zero-width HMAC watermark via `PORTABLE_WATERMARK_KEY`. | `--config`, `--releases-dir`, `--catalog`, `--output-dir`, `--watermark`, `--verify-watermark` |
| `toxic_backlink_and_detox.py` | Backlink CSV velocity Z-score ($Z > 3.5$), anchor Shannon entropy ($H < 2.5$), `/24` subnet clustering, `disavow.txt` (preserving `--existing-disavow`), plus `--dead-csv` Nginx 410/301 and Cloudflare Worker 410 generator. | `--csv`, `--existing-disavow`, `--dead-csv`, `--domain`, `--output-dir`, `--json` |
| `geo_content_architect.py` | Generates Fan-Out 4–8 sub-query FAQ blocks + Johnson boxes, Head-to-Head Comparison Matrix HTML (`ComparisonPage`/`Table`), `/support/` Hub (`TechArticle`/`FAQPage`), and 3,000-word Long-Form Listicle skeletons. | `--config`, `--input`, `--mode`, `--output-dir`, `--json` |
| `gsc_api_bridge.py` | Wilson-scored striking distance analyzer + Brian Kato RE2 intent classifier from GSC CSV exports or live Service Account JSON (`GSC_SERVICE_ACCOUNT_FILE` / `GSC_SERVICE_ACCOUNT_JSON`). | `--csv`, `--live`, `--site-url`, `--service-account`, `--output`, `--json` |
| `cora_lite_correlator.py` | Pure-Python Spearman $r_s$, Pearson $r$, exact Student's $t$ p-values, Benjamini-Hochberg FDR, Top-3 benchmark & deficit calculator on SERP JSON/HTML fixtures or live SERP API (`SERPAPI_API_KEY` / `GOOGLE_CSE_KEY`). | `--serp-json`, `--html-dir`, `--target-html`, `--keyword`, `--live`, `--output`, `--json` |
| `compress_assets.py` | Parallel `.gz` (level 9) and optional `.br` (quality 9, when `brotli` is installed) static asset pre-compressor. | `--dist-dir`, `--extensions`, `--min-size`, `--workers`, `--json` |
| `navboost_dwell_lock.js` | Passive, Chromium-compliant dwell/scroll telemetry script configured via `data-endpoint` or `window.PORTABLE_TELEMETRY_ENDPOINT`. | `<script defer src="/navboost_dwell_lock.js" data-endpoint="...">` |
| `live_site_crawler.py` | Polite stdlib live/staging crawler (redirects, broken links, SPA shell, `robots.txt` + `Content-Signal`, `llms.txt` v2.1, security headers). | `--url`, `--max-pages`, `--delay`, `--output`, `--json` |
| `schema_factory.py` | Schema.org **v30.1** `@graph` builder (`ProductGroup`, `DigitalProductPassport`, `ProfilePage`/`Credential`, `ConferenceEvent`) + 2026 retired-type deprecation linter. | `--build`, `--config`, `--lint-dir`, `--output`, `--json` |
| `sitemap_and_robots_architect.py` | 2026 `robots.txt` (training vs search vs `OAI-AdsBot`), Cloudflare `Content-Signal`, `llms.txt` v2.1, `agent.json`, `security.txt`, and WebMCP snippet builder. | `--config`, `--ai-train`, `--out-dir`, `--json` |
| `hreflang_and_international_engine.py` | BCP-47 validator, bidirectional reciprocity & canonical-conflict checker, HTML + XML `hreflang` sitemap builder. | `--clusters`, `--out-dir`, `--strict`, `--json` |
| `redirect_migration_validator.py` | Zero-drop auto-mapper, chain/loop/homepage-soft-404 validator, Netlify/Cloudflare/Nginx/Vercel/Apache redirect exporter. | `--csv`, `--old-urls`, `--new-urls`, `--out-dir`, `--strict`, `--json` |
| `content_decay_and_cannibalization.py` | Period-over-period GSC decay detector + query/page and HTML cosine cannibalization analyzer. | `--prev-csv`, `--curr-csv`, `--query-page-csv`, `--html-dir`, `--json` |
| `rag_chunk_and_geo_probe.py` | 180–550 token RAG chunk auditor + offline BM25 entity citation probe (optional env-gated API flags). | `--config`, `--html-dir`, `--queries-json`, `--json` |
| `paid_media_architect.py` | Google Search RSA 30c/90c validator, `OAI-AdsBot` check, Meta Andromeda diversity matrix, UTM builder/linter, Negative KW CSV, Break-Even ROAS/MER/LTV:CAC. | `--campaign`, `--out-dir`, `--economics`, `--json` |
| `tracking_and_analytics_auditor.py` | Repo + GTM JSON auditor for GA4, legacy `UA-`, Consent Mode v2 (4 signals), sGTM, Meta CAPI `event_id` dedup, Enhanced Conversions. | `--repo-root`, `--gtm-json`, `--json` |
| `cro_and_landing_auditor.py` | 12-point CRO heuristic page grader (with Flesch-Kincaid) + Frequentist A/B z-test, 95% CI, sample size & Chi-Square SRM guard. | `--html`, `--ab`, `--sample-size`, `--json` |
| `content_brief_and_calendar.py` | 90-day multi-channel editorial calendar (CSV + MD) and writer-ready SEO/GEO content briefs. | `--config`, `--weeks`, `--per-week`, `--out-dir`, `--json` |
| `multi_channel_repurposer.py` | 1-to-7 campaign atomization pack (LinkedIn, X, 45s video, newsletter, Reddit, Medium/Dev.to, AP press release). | `--input`, `--brand`, `--url`, `--out-dir`, `--json` |
| `lifecycle_email_and_outreach_builder.py` | Bulk-sender SPF/DKIM/DMARC/RFC 8058 validator + cold outreach, onboarding, review velocity, and winback flows. | `--audit-dns`, `--brand`, `--domain`, `--out-dir`, `--json` |
| `agency_proposal_and_roi_forecaster.py` | 12-month Conservative/Base/Aggressive forecast, retainer margin & pod calculator, 4-pillar exit valuation, and 1-page SOW generator. | `--brand`, `--retainer`, `--acv`, `--valuation`, `--out-sow`, `--json` |
| `before_after_snapshot.py` | Immutable baseline-vs-current delta retention report generator. | `--before`, `--after`, `--out-md`, `--json` |
| `ci_cd_templates.py` | Drop-in GitHub Actions, GitLab CI, Cloudflare `_headers`, and `pre-commit` SEO/GEO quality gates. | `--out-dir`, `--json` |
| `rank_rent_niche_scorer.py` | Digital Lead Asset (DLA) Kill Score (`0–100`), 4 Quick Filter Presets, PPL Offer ZIP-Coverage Evaluator, Paid-Ads equivalent CPL/CAC anchor math, `intitle`+`inurl` ratios, Anti-"Near Me" Title Cloud optimizer & EMD anchor guard (`1:2:1:1`). | `--candidates`, `--ppl-offers`, `--preset`, `--out-dir`, `--check-anchors`, `--domain`, `--keyword`, `--anchors`, `--not-emd`, `--json` |
| `ai_seo_cluster_planner.py` | Competitor CSV/JSON -> geo-intent buyer filter + unassigned tray -> tight page clustering -> `intitle`+`inurl` dual ratio -> unique-word content-depth sizer -> short 1–3 word nav labels -> cannibalization check -> `site_plan.json`. | `--input`, `--city`, `--niche`, `--primary-keyword`, `--brand`, `--domain`, `--phone`, `--strategy`, `--out-dir`, `--json` |
| `rank_rent_site_blueprint.py` | 5–7 page AI-cited Rank & Rent HTML builder enforcing DTB (`tel:` + SMS + form + email + license) vs PPL (strictly call-only, zero forms/email/SMS + compliance notice), `data-rag-chunk` capsule, embedded Google Map, Schema v30.1, `robots.txt` (`Content-signal` + AI bots), `llms.txt` v2.1, `llms-full.txt`, `.well-known/agent.json`, bidirectional internal link mesh. | `--spec`, `--out-dir`, `--json` |
| `lead_gen_diagnostics.py` | Backward `Traffic->Conversion->Lead` diagnostic, `<100`-session reliability gate, Double-CVR leverage, Paid-Ads savings, Dual-Line Rank Stabilization (`naked-IP` vs `GSC`), and client-safe redacted link-impact report. | `--input`, `--out-dir`, `--json` |

## Environment Variables

- `PORTABLE_WATERMARK_KEY`: Secret HMAC-SHA256 key used only when embedding or verifying zero-width watermarks in `pr_wire_and_entity_engine.py`. Never hardcoded.
- `GSC_SITE_URL`, `GSC_SERVICE_ACCOUNT_FILE`, `GSC_SERVICE_ACCOUNT_JSON`: Used by `gsc_api_bridge.py --live`.
- `SERPAPI_API_KEY` / `SERP_API_KEY` or `GOOGLE_CSE_KEY` + `GOOGLE_CSE_CX`: Used by `cora_lite_correlator.py --live`.
