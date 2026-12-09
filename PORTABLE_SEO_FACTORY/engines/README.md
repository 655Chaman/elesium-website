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

## Environment Variables

- `PORTABLE_WATERMARK_KEY`: Secret HMAC-SHA256 key used only when embedding or verifying zero-width watermarks in `pr_wire_and_entity_engine.py`. Never hardcoded.
- `GSC_SITE_URL`, `GSC_SERVICE_ACCOUNT_FILE`, `GSC_SERVICE_ACCOUNT_JSON`: Used by `gsc_api_bridge.py --live`.
- `SERPAPI_API_KEY` / `SERP_API_KEY` or `GOOGLE_CSE_KEY` + `GOOGLE_CSE_CX`: Used by `cora_lite_correlator.py --live`.
