# Portable SEO & GEO Factory (v2)
### Turnkey Drop-In Search & Generative Engine Optimization Infrastructure

> **PORTABILITY GUARANTEE:**  
> Drop `PORTABLE_SEO_FACTORY/` into **any codebase** (Next.js, Vite/React, Astro, Vue, Svelte, or static HTML), point an AI coding agent at it, and run the 5-step onboarding, brutal audit scorecard, and autonomous execution pipeline.  
> Commercial & attribution terms are defined in [`LICENSE_AND_ATTRIBUTION.md`](LICENSE_AND_ATTRIBUTION.md).

---

## Multi-Agent Auto-Discovery (Zero-Config Drop-In)

This kit includes thin auto-discovery entrypoints so every major coding agent automatically loads the 5-step workflow in [`AUTONOMOUS_AGENCY_ORCHESTRATOR.md`](AUTONOMOUS_AGENCY_ORCHESTRATOR.md):

| Agent / IDE | Entrypoint File | Behavior |
|---|---|---|
| **Claude Code** | [`CLAUDE.md`](CLAUDE.md) | Auto-loaded when working inside or referencing this directory |
| **OpenAI Codex / Universal** | [`AGENTS.md`](AGENTS.md) | Standard cross-agent instruction entrypoint |
| **Gemini App / Gemini CLI** | [`GEMINI.md`](GEMINI.md) | Auto-loaded Gemini context entrypoint |
| **Cursor** | [`.cursorrules`](.cursorrules) | Cursor project rule entrypoint |
| **Google Antigravity** | [`.agents/skills/sovereign-seo-geo/SKILL.md`](.agents/skills/sovereign-seo-geo/SKILL.md) | Native Antigravity skill trigger |

**Prompt to start in any agent:**
> *"Read `PORTABLE_SEO_FACTORY/AUTONOMOUS_AGENCY_ORCHESTRATOR.md` and begin Step 1 for this project."*

---

## 5-Step Execution Overview

1. **Step 1 — Intake:** Agent asks concise intake questions (business/ICP, domain/markets, current DA/traffic, **expected timeframe**, accessible tools, attribution choice) using [`PROJECT_QUESTIONNAIRE.md`](PROJECT_QUESTIONNAIRE.md).
2. **Step 2 — Brutal Scorecard & Calibration:** Agent runs `python3 PORTABLE_SEO_FACTORY/audit_scorecard.py --project-root . --expected-months <N> --da <DA>` to score **12 SEO + GEO dimensions (1–10)** and calibrate realistic 30–90 day vs 6–12+ month expectations.
3. **Step 3 — Split Plan & Confirmation:** Agent presents `[AGENT-AUTONOMOUS]` codebase upgrades vs `[OWNER / MANUAL]` off-page/credential actions and requests confirmation (including visible attribution vs white-label per [`LICENSE_AND_ATTRIBUTION.md`](LICENSE_AND_ATTRIBUTION.md)).
4. **Step 4 — Autonomous Execution:** Agent implements Compact Keywords pages, Fan-Out/Comparison/Support hubs, Anti-Slop cleanup, JSON-LD `@graph`, Internal Link Mesh, `llms.txt`, CWV fixes, calculators, and consented attribution.
5. **Step 5 — Verification & Handover:** Agent runs deterministic validators + project build and delivers the prioritized manual off-page checklist.

---

## Honest Architecture: Offline Tools vs External APIs vs Human SOPs

To avoid false automation claims, every component in this kit falls into one of three explicit categories:

### 1. Offline Deterministic Tools (100% Local Python Stdlib)
Run directly against your repository with zero external network dependencies:
- `audit_scorecard.py` — 12-dimension brutal SEO + GEO repository scorecard, timeframe check, and split remediation plan
- `brutal_site_grader.py` — Config-aware 9-pillar site & dist auditor with domain-age timeline calibration and JSON/Markdown scorecard
- `free_keyword_miner.py` — Zero-cost ($0) Google Autocomplete & GSC strike-zone keyword miner (`--offline` seed mode supported)
- `auto_pilot.py` — Codebase scanner, brutal grader, keyword miner, programmatic generator runner, and audit coordinator
- `setup_wizard.py` — Interactive & `--defaults` `project_config.json` wizard
- `generator_engine.py` — Programmatic BOFU keyword matrix, trailing-slash HTML (`<slug>/index.html`), sitemap & `llms.txt` compiler
- `compliance_gatekeeper.py` — 12-gate Compact Keyword, 78+ anti-slop, Jaccard overlap (< 0.55), CWV & schema gatekeeper
- `verify_schema_integrity.py` — Zero-defect JSON-LD AST & trailing-slash canonical validator
- `core_web_vitals_auditor.py` — 14.6KB TCP `cwnd`, CLS, INP, and DOM physics auditor
- `internal_link_mesh_optimizer.py` — Directed graph PageRank / orphan / anchor-entropy analyzer (`*.html` & `<slug>/index.html`)
- `cid_converter.py` — Google Maps hex-to-decimal CID converter & permanent URL generator
- `gsc_regex_analyzer.py` — Offline RE2 regex analyzer for exported Google Search Console CSVs
- `image_geotag_engine.py` — Config-driven local EXIF/geotag image metadata helper (uses Pillow)
- `engines/` — Specialized deterministic analyzers, sanitizers (`geo_anti_slop_sanitizer.py`, `geo_content_architect.py`, `faceted_navigation_engine.py`, `kml_map_builder.py`, `pr_wire_and_entity_engine.py`, `server_log_auditor.py`, `toxic_backlink_and_detox.py`)

### 2. External API Connectors & Edge Middleware (Require Credentials / Hosting)
Require owner-supplied API keys, DNS verification, or edge deployment:
- `portable_instant_indexer.py` — Broadcasts URL batches to `api.indexnow.org` (requires live hosted 32-hex key `.txt` file; note Bing/Yandex use IndexNow while Google uses sitemaps/GSC)
- `dynamic_crawler_router.py` & `examples/cloudflare_worker_crawler_router.js` — Server/Cloudflare Worker middleware serving lean Markdown to AI crawlers (`GPTBot`, `PerplexityBot`, `ClaudeBot`, `OAI-SearchBot`)
- Live probe mode in `audit_scorecard.py --live-url <URL>` — Optional HTTP status/header probe for `robots.txt`, `llms.txt`, and `sitemap.xml`

### 3. Human SOP Playbooks (`playbooks/MODULE_01`–`MODULE_16`)
Step-by-step strategic and manual execution guides for off-page, authority, Core Update/GSC recovery, `$0` competitive intelligence, Chris M. Walker GEO, and conversion workflows that cannot be automated from inside a code repo. See [`playbooks/README.md`](playbooks/README.md).

---

## Complete v2 Directory Map

```
PORTABLE_SEO_FACTORY/
├── CLAUDE.md                                # Claude Code auto-discovery entrypoint
├── AGENTS.md                                # Codex / universal agent entrypoint
├── GEMINI.md                                # Gemini App / CLI entrypoint
├── .cursorrules                             # Cursor IDE entrypoint
├── .agents/skills/sovereign-seo-geo/SKILL.md # Antigravity skill entrypoint
├── AUTONOMOUS_AGENCY_ORCHESTRATOR.md        # Master 5-step onboarding & 9-phase execution spec
├── LICENSE_AND_ATTRIBUTION.md               # Commercial agency usage & anti-cloaking attribution rules
├── PROJECT_QUESTIONNAIRE.md                 # Step 1 intake questions & canonical config schema
├── PROMPT_PACK.md                           # Copy-paste agent starter prompts
├── VERSION                                  # Release version stamp
├── CHANGELOG.md                             # Version history
├── README.md                                # This v2.1 architecture guide
│
├── audit_scorecard.py                       # 12-dimension brutal SEO+GEO auditor & split plan
├── brutal_site_grader.py                    # Deep technical & content grading companion
├── free_keyword_miner.py                    # Offline compact keyword mining helper
├── report_exporter.py                       # White-label HTML / Markdown / DOCX executive exporter
├── self_test.py                             # Isolated zero-slop / zero-error smoke verifier
├── package_release.py                       # Clean versioned commercial .zip release builder
├── auto_pilot.py                            # Autonomous CLI pipeline coordinator
├── setup_wizard.py                          # Interactive project_config.json wizard
├── generator_engine.py                      # Programmatic BOFU keyword & page generator
├── compliance_gatekeeper.py                 # 12-gate Compact Keyword & quality auditor
├── verify_schema_integrity.py               # JSON-LD AST validator
├── core_web_vitals_auditor.py               # DOM physics, 14.6KB cwnd, CLS & INP auditor
├── internal_link_mesh_optimizer.py          # PageRank graph & orphan detector
├── dynamic_crawler_router.py                # AI bot markdown content-negotiation adapter
├── portable_instant_indexer.py              # IndexNow API broadcaster
├── gsc_regex_analyzer.py                    # Offline GSC CSV RE2 regex analyzer
├── cid_converter.py                         # Google Maps Hex/Decimal CID converter
├── image_geotag_engine.py                   # Image EXIF geotagging helper
│
├── engines/                                 # Modular deterministic analyzers & sanitizers (11 engines)
│   ├── README.md
│   ├── __init__.py
│   ├── compress_assets.py
│   ├── cora_lite_correlator.py
│   ├── faceted_navigation_engine.py
│   ├── geo_anti_slop_sanitizer.py
│   ├── geo_content_architect.py
│   ├── gsc_api_bridge.py
│   ├── kml_map_builder.py
│   ├── navboost_dwell_lock.js
│   ├── pr_wire_and_entity_engine.py
│   ├── server_log_auditor.py
│   └── toxic_backlink_and_detox.py
│
├── calculators/                             # Generic parameterized interactive tools
│   └── b2b_roi_payback_calculator.html      # Parameterized B2B ROI & CAC payback calculator
│
├── templates/                               # Production page, schema & manifest templates
│   ├── bofu_landing_page.tmpl
│   ├── interactive_calculator_widget.tmpl
│   ├── llms_manifest.tmpl
│   └── local_schema.tmpl
│
├── generated_pages/                         # Ephemeral build output staging (.gitkeep)
│
├── examples/                                # Neutral reference configs, queries, swipes & calculators
│   ├── sample_project_config.json           # Neutral B2B SaaS reference config (Acme Cloud)
│   ├── sample_gsc_queries.csv               # Neutral GSC query export example (acme-cloud)
│   ├── negative_keywords_b2b.csv            # B2B Google Ads negative keyword firewall list
│   ├── SWIPE_GOOGLE_ADS_AND_WHATSAPP.md     # Google Ads RSA hooks & 8 WhatsApp objection scripts
│   ├── cloudflare_worker_crawler_router.js  # Portable-Cloudflare-GEO edge router
│   └── calculators/                         # Niche vertical calculator examples (USD/generic)
│       ├── agent_vram_gpu_cluster_sizer.html
│       ├── b2b_seo_roi_payback_model.html
│       ├── dpdp_act_penalty_exposure_calculator.html
│       ├── enterprise_rag_latency_simulator.html
│       └── token_cost_arbitrage_calculator.html
│
└── playbooks/                               # Knowledge & Human SOP Manuals (MODULE_01 - MODULE_18)
    ├── README.md
    ├── MODULE_01_EDWARD_STURM_COMPACT_KEYWORDS.md
    ├── MODULE_02_SEO_ROCKSTARS_2026_ELITE_INTELLIGENCE.md
    ├── MODULE_03_ADRIAN_GANA_LOCAL_SEO_GBP_DOMINATION.md
    ├── MODULE_04_AEO_GEO_LLM_AUTHORITY_STACK.md
    ├── MODULE_05_MICROSaaS_LINK_MAGNET_FACTORY.md
    ├── MODULE_06_PARASITE_SYNDICATION_OFFPAGE_AUTHORITY.md
    ├── MODULE_07_GSC_RE2_INTELLIGENCE_AI_OVERVIEWS.md
    ├── MODULE_08_COMMERCIAL_AGENCY_OPERATOR_GUIDE.md
    ├── MODULE_09_AISCO_AI_SEARCH_CRAWLER_OPTIMIZATION.md
    ├── MODULE_10_AAEO_AUTONOMOUS_AI_ENGINE_OPTIMIZATION.md
    ├── MODULE_11_PROGRAMMATIC_INTERNAL_LINKING_GRAPH_THEORY.md
    ├── MODULE_12_CORE_WEB_VITALS_DOM_PHYSICS_SUB_SECOND_CRP.md
    ├── MODULE_13_CORE_UPDATE_AND_GSC_RECOVERY_RUNBOOK.md
    ├── MODULE_14_ZERO_COST_COMPETITIVE_INTELLIGENCE_AND_FREE_STACK.md
    ├── MODULE_15_CONVERSION_SYSTEMS_ADS_ANTI_SLOP_AND_OFFPAGE.md
    ├── MODULE_16_CHRIS_WALKER_GEO_AI_SEARCH_MASTERY.md
    ├── MODULE_17_PROMPT_CHEAT_CODES_AND_MULTI_AGENT_PROMPTS.md
    └── MODULE_18_CMS_ADAPTERS_WORDPRESS_SHOPIFY_WEBFLOW.md
```

---

## Commercialization Packages (USD Reference)

- **Tier 1 — Pilot Architecture Sprint ($2,000–$4,500):** 12-dimension baseline audit, 50 compact BOFU landing pages, 1 interactive calculator, `llms.txt` manifest, Schema `@graph`, IndexNow setup.
- **Tier 2 — Enterprise Multi-Agent Suite ($7,500–$18,000):** 250+ BOFU & comparison pages, 3 interactive calculators, local schema/CID architecture, GSC RE2 telemetry, and off-page syndication SOPs.
- **Tier 3 — White-Label Agency Fulfillment:** Deliver technical & GEO infrastructure under a white-label attribution-removal license (`"attribution_enabled": false`). See [`playbooks/MODULE_08_COMMERCIAL_AGENCY_OPERATOR_GUIDE.md`](playbooks/MODULE_08_COMMERCIAL_AGENCY_OPERATOR_GUIDE.md) and [`LICENSE_AND_ATTRIBUTION.md`](LICENSE_AND_ATTRIBUTION.md).
