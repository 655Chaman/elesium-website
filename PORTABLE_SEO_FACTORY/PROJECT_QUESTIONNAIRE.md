# Portable SEO & GEO Factory — Project Intake Questionnaire

Before modifying a single line of target project code, your AI agent MUST complete **Step 1 (Intake)** by collecting these concise inputs from the project owner and persisting `project_config.json` (or running `python3 PORTABLE_SEO_FACTORY/setup_wizard.py`).

Never invent metrics, certifications, client review ratings, or external profile URLs. Any unverified field must remain omitted.

## Step 1 Essential Intake Questions (Ask First)

1. **Business, Product & ICP:** What does the business sell, who is the primary buyer persona, and what is the core conversion CTA/route?
2. **Domain, Markets & Currency:** What is the canonical production domain, target geographic market (`geo_focus`), and billing currency (`USD`, `EUR`, `GBP`, etc.)?
3. **Current Domain Authority & Baseline Traffic:** What is the estimated current DR/DA (e.g., `5` for new domains) and approximate monthly organic traffic?
4. **Expected Timeframe (Months):** Within how many months does the owner expect measurable rankings or pipeline impact (used by `audit_scorecard.py --expected-months <N> --da <DA>`)?
5. **Accessible Tools, Hosting & License Tier:** Which deployment/analytics tools are available (Next.js/Vite/Astro/WordPress/Shopify/Webflow, Cloudflare/Vercel, GSC, IndexNow), and does this project use **Tier A Standard Edition** (`attribution_enabled: true`, keeps visible `https://elesium.online/` credit for updates & showcase eligibility) or a **Tier B White-Label Agency License** (`attribution_enabled: false`)?

## Canonical `project_config.json` Schema

| # | Question for Business Owner | Canonical JSON Key | Example / Notes |
| :--- | :--- | :--- | :--- |
| **1** | **Company / Brand Name** | `brand_name`, `legal_entity_name` | `"Acme Cloud"` / `"Acme Cloud Systems Inc."` |
| **2** | **Canonical Production Domain** | `domain_url` | `"https://acme-cloud.example"` (HTTPS, no trailing slash) |
| **3** | **One-Sentence Positioning & Value Prop** | `tagline`, `business_model` | `"B2B Infrastructure SaaS"` |
| **4** | **Target Geographic Market & Currency** | `geo_focus`, `currency`, `target_cities` | `"United States & EU"`, `"USD"`, `["San Francisco", "London"]` |
| **5** | **Primary Industry / Niche** | `primary_industry` | `"Cloud Infrastructure & FinOps SaaS"` |
| **6** | **Core Commercial Topics (3–5 Hubs)** | `hub_categories` | High-margin service or product categories |
| **7** | **Target Buyer Personas (3–5 Roles)** | `target_personas` | `"CTOs"`, `"VP of Cloud Infrastructure"`, `"SRE Directors"` |
| **8** | **Unspoken Engineering Differentiators** | `capabilities` | Concrete features competitors omit or cannot verify |
| **9** | **Transparent Pricing Tiers** | `pricing_tiers` | Array of `{phase, name, price_display, numeric_price, currency, description}` |
| **10** | **Verified Evidence / SLAs (Only Real)** | `verified_evidence_claims` | Only factual SLAs, benchmarks, or guarantees you can prove |
| **11** | **Primary Call-To-Action & Route** | `primary_cta`, `conversion_route` | `"Request Free Cluster Audit"`, `"/audit/"` |
| **12** | **Current DA & Expected Timeline** | `estimated_da`, `expected_months` | `5` (0–100), `3` (months) |
| **13** | **Verified External Profiles (`sameAs`)** | `verified_same_as` | **Only live, published URLs** (GitHub, LinkedIn, Clutch, etc.) |
| **14** | **Organization Contact & Coordinates** | `contact_email`, `telephone`, `address`, `geo` | Required only for valid LocalBusiness/Organization JSON-LD |
| **15** | **Tech Stack & Built Output Directory** | `frontend_framework`, `dist_dir` | `"nextjs" \| "vite_react" \| "astro" \| "html"`; `"dist"` or `"out"` |
| **16** | **License Attribution Setting** | `attribution_enabled`, `attribution_mode` | `true` / `"standard_credit"` (visible footer link) or `false` / `"white_label"` |
| **17** | **Optional IndexNow Key (Bing/Yandex)** | `indexnow_key` | Leave empty if unused; note Google ignores IndexNow |

> **Interactive Setup:** Run `python3 PORTABLE_SEO_FACTORY/setup_wizard.py` or inspect [`examples/sample_project_config.json`](examples/sample_project_config.json) for a clean reference configuration.
