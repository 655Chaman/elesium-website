# Copy-Paste Agent Prompt Pack (Drop-In Quick Start)

Drop `PORTABLE_SEO_FACTORY/` into your website repository root, then paste the prompt for your coding agent below.

---

## 1. Universal Prompt (Claude Code, OpenAI Codex, Cursor, Gemini CLI, Antigravity)

> Read `PORTABLE_SEO_FACTORY/AUTONOMOUS_AGENCY_ORCHESTRATOR.md` and follow the 5-Step Onboarding & Execution Workflow strictly in order.
>
> 1. Inspect my codebase first and ask only the concise Step 1 intake questions (`PROJECT_QUESTIONNAIRE.md`).
> 2. Run `python3 PORTABLE_SEO_FACTORY/audit_scorecard.py --project-root . --expected-months <N> --da <DA>` AND show me a brutal 1-10 scorecard plus an honest timeframe reality check.
> 3. Split every fix into `[AGENT-AUTONOMOUS]` vs `[OWNER / MANUAL]`, confirm my attribution choice (`LICENSE_AND_ATTRIBUTION.md`), and wait for my approval before modifying project files.

---

## 2. $0 Keyword & Query Fan-Out Discovery Prompt

> Using `PORTABLE_SEO_FACTORY/free_keyword_miner.py` (and `gsc_regex_analyzer.py` if I supply `Queries.csv`), mine live BOFU, comparison, and question queries for my product without paid APIs. Rank the top 20 targets by commercial intent and propose exact page slugs and 40-50 word Answer Capsules.

---

## 3. Post-Drop Recovery / GSC Fix Prompt

> Run `python3 PORTABLE_SEO_FACTORY/verify_schema_integrity.py` and `python3 PORTABLE_SEO_FACTORY/brutal_site_grader.py --repo-root .` first, read `playbooks/MODULE_13_CORE_UPDATE_AND_GSC_RECOVERY_RUNBOOK.md`, and list every duplicate canonical, empty SPA shell, unbacked AggregateRating, stub page (`noindex, follow`), or broken `robots.txt` directive in my repo before touching code.

---

## 4. Client Deliverable Export Prompt (For Agencies)

> Export the completed scorecard into a client-ready DOCX and printable HTML report using `python3 PORTABLE_SEO_FACTORY/report_exporter.py --input BRUTAL_SEO_GEO_SCORECARD.md --brand "<CLIENT>"`, keeping `[AGENT-AUTONOMOUS]` vs `[OWNER / MANUAL]` sections clearly separated.
