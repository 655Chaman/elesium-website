# Copy-Paste Agent Prompt Pack (v3.2 — Drop-In Quick Start)

Drop `PORTABLE_SEO_FACTORY/` into your website repository root, then paste the prompt below into **Claude Code, OpenAI Codex, Gemini CLI, Cursor, Windsurf, or Antigravity**.

---

## 1. Universal 5-Step SEO & GEO Audit Prompt
> Read `PORTABLE_SEO_FACTORY/AUTONOMOUS_AGENCY_ORCHESTRATOR.md` and run Steps 1–3 strictly in order before modifying any project files.
> 1. Inspect my codebase and ask only the concise Step 1 intake questions (`PROJECT_QUESTIONNAIRE.md`).
> 2. Run `python3 PORTABLE_SEO_FACTORY/factory.py audit --project-root . --expected-months <N> --da <DA>` and show the brutal 1–10 scorecard + realistic timeline calibration.
> 3. Split fixes into `[AGENT-AUTONOMOUS]` vs `[OWNER / MANUAL]`, confirm my license tier (`LICENSE_AND_ATTRIBUTION.md`), and wait for approval.

---

## 2. Full Digital Marketing Agency Audit (SEO + Tracking + Paid + CRO)
> Run:
> - `python3 PORTABLE_SEO_FACTORY/factory.py tracking --repo-root . --json`
> - `python3 PORTABLE_SEO_FACTORY/factory.py schema --lint-dir . --json`
> - `python3 PORTABLE_SEO_FACTORY/factory.py cro --html index.html --json`
> Summarize every critical leak (Consent Mode v2, duplicate GA4, Meta CAPI dedup, retired Schema.org types like May 2026 `FAQPage`, CRO friction) and generate an interactive HTML Command Center via `factory.py dash`.

---

## 3. Multi-Client Onboarding & 90-Day Deliverables
> Create an isolated workspace via `python3 PORTABLE_SEO_FACTORY/factory.py client init <slug> --brand "<NAME>" --domain "<URL>" --tier white_label`, generate a 90-day editorial calendar & briefs (`factory.py briefs`), build a Paid Media blueprint (`factory.py paid`), and export a client-ready SOW + executive report (`factory.py proposal` + `factory.py report`).

---

## 4. Connect the Native Local MCP Server (`14` Live Tools)
> Register `PORTABLE_SEO_FACTORY/mcp_server.py` using `PORTABLE_SEO_FACTORY/examples/mcp_config_examples.json` so your agent can invoke `audit_repository`, `validate_schema`, `audit_tracking`, `audit_cro_page`, `analyze_ab_test`, `calculate_paid_economics`, `forecast_agency_roi`, `audit_email_deliverability`, `lint_anti_slop`, `list_agency_clients`, `score_rank_rent_niche`, `check_emd_anchors`, `plan_ai_seo_clusters`, and `diagnose_lead_funnel` directly.

---

## 5. One-Command Local AI SEO, Rank & Rent & Backward Funnel Pipeline
> 1. Score niches/PPL coverage: `python3 PORTABLE_SEO_FACTORY/factory.py rank-rent --candidates examples/sample_rank_rent_niches.json --preset team_targets --ppl-offers examples/sample_ppl_offers.json --out-dir dist/rr --json`
> 2. Run the full automated build chain (`competitor CSV -> tight clusters -> AI-cited DTB or call-only PPL site -> Schema + Anti-Slop checks`): `python3 PORTABLE_SEO_FACTORY/factory.py ai-seo-kit --input examples/sample_competitor_keywords.csv --city "Austin, TX" --niche "plumbing" --primary-keyword "plumbing company austin" --brand "Austin Plumbing Experts" --domain "https://austinplumbingexperts.example" --phone "+1-512-555-0199" --strategy DTB --out-dir dist/austin_kit`
> 3. Run backward funnel, dual-line rank trust & redacted link-impact reporting: `python3 PORTABLE_SEO_FACTORY/factory.py lead-diag --input examples/sample_lead_diagnostics.json --out-dir dist/diag --json`
