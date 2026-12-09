# MODULE 14: Zero-Cost ($0) Competitive Intelligence, Query Fan-Out & Authority Stack

> **Goal:** Execute agency-grade keyword discovery, SERP competitor reverse engineering, AI Overview capture, and entity-wide topic coverage with **$0/month in paid SEO APIs** (no Ahrefs, Semrush, or DataForSEO subscription required).
> **Companion Scripts:** `free_keyword_miner.py`, `gsc_regex_analyzer.py`, `engines/geo_content_architect.py`.

---

## 1. The $0 Enterprise Intelligence Stack

| Paid Tool Replaced | Free $0 Alternative | What You Extract |
|---|---|---|
| **Semrush / Ahrefs Keyword Explorer** | `free_keyword_miner.py` (`suggestqueries.google.com`) | Live Google Autocomplete demand, BOFU modifiers, comparison (`vs` / `alternative`), and question triggers |
| **Keyword Rank Tracker / CTR Audit** | GSC Export + `gsc_regex_analyzer.py` | 4-Quadrant opportunity radar: Q1 AI Overview Zero-Click, Q2 Striking Distance (`pos 4–10.9`), Q3 Cash Machines, Q4 Neglected |
| **Backlink Explorer (Paid)** | **Bing Webmaster Tools** Backlinks Report + Common Crawl / OpenPageRank | Free verified referring domains & competitor backlink comparison (works on ANY verified site inside Bing WMT) |
| **Paid SERP Competitor Matrix** | Manual / Incognito Dual-Context SERP + Client Pricing Review | Page word count, pricing visibility, comparison tables, FAQ structure, AI Overview citation sources |

---

## 2. Step-by-Step $0 Keyword & Query Fan-Out Workflow

### Phase A: Automated `$0` Autocomplete + GSC Discovery
Run:
```bash
python3 PORTABLE_SEO_FACTORY/free_keyword_miner.py \
  --config PORTABLE_SEO_FACTORY/project_config.json \
  --gsc-csv Queries.csv \
  --gl us
```
Prioritize results using this exact hierarchy:
1. **Tier 1 (Fastest 30–60d Cash Flow):** `BOFU_COMMERCIAL` (`<service> pricing`, `<service> agency`, `<capability> for <persona>`) and `COMPARISON` (`<competitor> alternative`, `<brand> vs <competitor>`).
2. **Tier 2 (AI Citation Engines):** `AEO_QUESTION` (`what is ...`, `how does ...`, `difference between ...`) mapped directly to 40–50 word **Answer Capsules**.
3. **Tier 3 (Pain-Point Capture):** `PROBLEM_STATE` (`why is <tool> slow`, `<system> timeout fix`) linked into diagnostic checklists and solution CTAs.

### Phase B: Chris M. Walker GEO & Fan-Out Sub-Query Coverage
Modern AI retrieval (Perplexity, ChatGPT Search, Google AI Overviews) decomposes a single user prompt into **5–12 sub-queries** ("query fan-out"). A page wins the AI citation only when it answers the fan-out cluster cleanly:
- **Sub-Query 1 (Definition / Mechanism):** 40–50 word Answer Capsule directly under the top heading.
- **Sub-Query 2 (Total Cost / Pricing):** Transparent pricing anchors or range tables (sites hiding prices behind "Contact Sales" frequently lose AI recommendation slots).
- **Sub-Query 3 (Alternatives & Trade-offs):** Unbiased comparison table plus honest `"NOT right for you if..."` section.
- **Sub-Query 4 (Implementation Timeline & Prerequisites):** Clear onboarding timeframe and technical prerequisites.
- **Sub-Query 5 (Security / Compliance / Governance):** Explicit verifiable facts only (never invent badges).

Use `engines/geo_content_architect.py` to generate Fan-Out clusters, comparison blueprints, and `/support/` knowledge base hubs.

---

## 3. The Listicle & Third-Party Corroboration Playbook (Manual + Agent Prep)

LLMs heavily weight **independent consensus** ("Best X for Y in 2026" listicles, Reddit discussions, G2/Clutch reviews, GitHub repos, YouTube explainers) alongside your own domain.

### High-ROI Off-Page Consensus Actions
1. **The Listicle Hunter Workflow:**
   - Search `"best <category> tools"`, `"top <service> agencies for <niche>"`, `"<competitor> alternatives"` in Google and Perplexity.
   - Export the top 15 ranking third-party listicles & newsletters.
   - Pitch editorial inclusion with concise **ready-to-paste positioning**: 1-sentence category fit, transparent starting price, 1 verifiable proof point, and honest non-fit criteria.
2. **The `/support/` Documentation Authority Hub:**
   - Publish public, indexable integration guides, troubleshooting docs, and FAQ articles under `/support/` or `/docs/`.
   - AI assistants ingest clean public docs rapidly when resolving "does Tool X integrate with Y" or "how to fix error Z" buyer evaluation queries.
3. **Dual-Context SERP Check:**
   - Always inspect target commercial queries across **both** standard clean browser search AND AI answer engines (ChatGPT/Perplexity) to see which citation sources currently dominate—do not optimize blind.
