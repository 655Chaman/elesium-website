# Portable SEO, GEO & Digital Marketing Agency OS (`v3.2.0`)
### Turnkey Drop-In Operating System for Digital Marketing Agencies, General Marketing Agencies & SEO Agencies

> **ZERO-DEPENDENCY PORTABILITY GUARANTEE:**  
> Drop `PORTABLE_SEO_FACTORY/` into **any website codebase** (Next.js, Vite/React, Astro, Vue, Svelte, WordPress/Shopify/Webflow themes, or static HTML), run **`python3 PORTABLE_SEO_FACTORY/factory.py doctor`** (or point Claude Code / Codex / Gemini / Cursor / Antigravity at it), and run full-stack audits, live crawls, Schema.org v30.1 checks, Tracking/Consent Mode v2 audits, Paid Media blueprints, CRO A/B tests, Email deliverability checks, Interactive Dashboards, Client Reports, and Native MCP Tools.  
> Commercial licensing & safe attribution terms: [`LICENSE_AND_ATTRIBUTION.md`](LICENSE_AND_ATTRIBUTION.md).

---

## Quick Start (30 Seconds)

```bash
# 1. Verify environment (0 pip installs required for core modules)
python3 PORTABLE_SEO_FACTORY/factory.py doctor

# 2. Run the brutal 12-dimension SEO + GEO scorecard on any repo
python3 PORTABLE_SEO_FACTORY/factory.py audit --project-root . --domain https://client.com --expected-months 6 --da 15

# 3. Open an interactive Agency Command Center Dashboard in any browser
python3 PORTABLE_SEO_FACTORY/factory.py audit --project-root . --format json > audit.json
python3 PORTABLE_SEO_FACTORY/factory.py dash --audit-json audit.json --agency-name "Your Agency" --out dashboard.html

# 4. Run full end-to-end self-verification suite
python3 PORTABLE_SEO_FACTORY/factory.py test
```

### Multi-Agent Auto-Discovery + Native MCP Server (`v3.2.0`)
Drop this folder into any repo and your AI coding agent auto-discovers the 5-step workflow:
- **Claude Code:** [`CLAUDE.md`](CLAUDE.md) | **Codex / Universal:** [`AGENTS.md`](AGENTS.md) | **Gemini:** [`GEMINI.md`](GEMINI.md) | **Cursor:** [`.cursorrules`](.cursorrules) | **Antigravity:** [`.agents/skills/sovereign-seo-geo/SKILL.md`](.agents/skills/sovereign-seo-geo/SKILL.md)
- **Native Stdio MCP Server (`14` live tools):** `python3 PORTABLE_SEO_FACTORY/mcp_server.py` (paste-ready config in [`examples/mcp_config_examples.json`](examples/mcp_config_examples.json)).

---

## What Makes `v3.2.0` a Complete Agency Operating System

| Agency Department | Key Executable Tools (`factory.py <cmd>`) | Playbooks |
|---|---|---|
| **Control Plane & Multi-Client** | `doctor`, `init`, `client` (isolated `clients/<slug>/` workspaces + MRR rollup), `dash` (interactive HTML Command Center), `mcp` (14-tool stdio MCP server) | `MODULE_08`, `MODULE_25` |
| **Technical SEO & Enterprise** | `audit`, `grade`, `crawl` (live/staging crawler), `schema` (Schema.org **v30.1** + retired May 2026 `FAQPage` linter), `hreflang`, `migrate` (5-platform 301 maps), `decay` (GSC decay + cannibalization), `links`, `cwv`, `log-audit`, `detox`, `ci` | `MODULE_01`, `11`, `12`, `13`, `18`, `24` |
| **GEO, AEO & Agentic Web (Dec 2026 Specs)** | `discovery` (`Content-Signal`, `OAI-AdsBot`, `GoogleOther`, `__usage_ai-training`, **`llms.txt` v2.1**, `agent.json`, WebMCP), `rag-probe` (RAG chunk + BM25 probe), `generate`, `slop` | `MODULE_04`, `09`, `10`, `16`, `26` |
| **Paid Media & Performance** | `paid` (Google RSA 30c/90c linter, Meta Andromeda creative matrix, ChatGPT Ads `OAI-AdsBot`, UTM linter, Negative KW CSV, MER/ROAS/LTV:CAC) | `MODULE_15`, `MODULE_19` |
| **Analytics & Tracking** | `tracking` (GA4, legacy `UA-` removal, duplicate ID check, **Consent Mode v2 4 signals**, **sGTM**, **Meta CAPI `event_id` dedup**, Enhanced Conversions) | `MODULE_07`, `MODULE_20` |
| **CRO & Experimentation** | `cro` (12-point HTML heuristic grader + Flesch-Kincaid + Frequentist A/B z-test, 95% CI, sample size & **SRM** guard) | `MODULE_21` |
| **Content, Social, PR & Email** | `keywords`, `briefs` (90-day calendar + writer briefs), `repurpose` (1-to-7 atomization pack), `email` (SPF/DKIM/DMARC/RFC 8058 + 5 flows) | `MODULE_06`, `14`, `22`, `23` |
| **Sales, Proposals & Exit Value** | `proposal` (12m ROI forecast, retainer gross margin, 4-pillar exit valuation, 1-page SOW), `diff` (before/after retention proof), `report` (HTML + `.docx`) | `MODULE_08`, `15`, `17`, `25` |
| **Local AI SEO, Rank & Rent / DLA** | `ai-seo-kit` (1-command pipeline), `rank-rent` (Kill Score `0–100`, 4 Presets, PPL Offers, Paid CAC, Title Cloud, EMD guard), `cluster` (competitor CSV -> geo-intent clusters -> `site_plan.json`), `dla-site` (5–7 page AI-cited DTB vs call-only PPL builder), `lead-diag` (backward funnel, Double-CVR, dual-line rank trust, redacted link report) | `MODULE_03`, `MODULE_27`, `MODULE_28` |
| **Interactive Link-Magnet Suite** | **10 responsive, zero-dependency embeddable calculators** under [`calculators/`](calculators/) (SEO/GEO ROI, Paid MER/ROAS, Agency Margin, A/B SRM, Cold Outbound, CRO Lift, Local GBP, B2B Payback, Rank & Rent DLA Portfolio, Local Lead Funnel & Double-CVR) | `MODULE_05` |
| **Ready-to-Sign Agency Templates** | [`templates/agency/`](templates/agency/) — SOW, QBR Deck Outline, 30-60-90 Onboarding Checklist, Mutual NDA, Creative Brief, Pricing Sheet CSV, 18-Step Local Site Launch SOP, Link-Impact Log CSV, Rank & Rent Lease Agreement, GBP Upsell Script | `MODULE_08`, `25`, `27`, `28` |

---

## Playbooks Library (`MODULE_01` – `MODULE_28`)
Full index: [`playbooks/README.md`](playbooks/README.md).  
Engine flags & env vars: [`engines/README.md`](engines/README.md).  
Release notes: [`CHANGELOG.md`](CHANGELOG.md).

---

## Commercial Licensing SKUs (`LICENSE_AND_ATTRIBUTION.md`)
- **Tier A — Standard Growth Edition (`attribution_mode: "standard_credit"`):** Deploy on your licensed domain; keep visible brand credit (`Powered by Elesium` -> `https://elesium.online/`) in footer/embeds/`llms.txt` to retain updates & showcase eligibility.
- **Tier B — White-Label Agency Edition (`attribution_mode: "white_label"`):** Cleanly removes all Elesium credits across generated HTML, dashboards, calculators, `llms.txt`, and client-facing HTML/DOCX deliverables.

> **Verification:** Run `python3 PORTABLE_SEO_FACTORY/package_release.py --verify` to build a clean release `.zip` (excluding `clients/`, `snapshots/`, `dist/`, `generated_reports/`, `__pycache__/`, `.DS_Store`, runtime configs) and verify it end-to-end inside an isolated extraction sandbox.
