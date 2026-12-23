# Client 30-60-90 Day Onboarding Checklist

## Day 0 — Kickoff & Access
- [ ] Contract & deposit cleared
- [ ] Workspace initialized: `python3 factory.py client init <slug> --brand "..." --domain "https://..."`
- [ ] Intake Questionnaire completed (`PROJECT_QUESTIONNAIRE.md`)
- [ ] Access collected: GSC, GA4, GTM, Google Ads, Meta Business Manager, CMS/Git repo, Cloudflare/DNS, GBP

## Days 1–7 — Diagnostic & First Quick Win
- [ ] Run `audit_scorecard.py`, `brutal_site_grader.py`, `live_site_crawler.py`, `tracking_and_analytics_auditor.py`
- [ ] Save immutable baseline snapshot in `clients/<slug>/snapshots/`
- [ ] Export Client Command Center HTML (`agency_dashboard.py`) + Executive Report (`report_exporter.py`)
- [ ] Ship 1 high-visibility Week 1 win (fix critical broken canonical / schema error / duplicate GA4 tag)

## Days 8–30 — Technical & Demand Foundation
- [ ] Deploy `robots.txt` (`Content-Signal` + AI bots), `sitemap.xml`, `llms.txt` v2.1, `/.well-known/agent.json`
- [ ] Launch initial Compact BOFU pages + `/compare/` page + interactive calculator embed
- [ ] Upload Google Ads negative keyword firewall + validate Consent Mode v2 (4 signals) & CAPI `event_id`
- [ ] Attach CI/CD regression gate (`python3 factory.py ci`)

## Days 31–60 — Scale & Experimentation
- [ ] Launch 90-day content brief cadence (`content_brief_and_calendar.py`) + 1-to-7 repurposing
- [ ] Run first statistically sized CRO A/B test (`cro_and_landing_auditor.py`)
- [ ] Deploy Meta Andromeda creative diversity matrix + email lifecycle flows
- [ ] Pitch top 15 third-party listicles & Digital PR data angle

## Days 61–90 — Proof & Renewal
- [ ] Re-run full audit & generate `before_after_snapshot.py` delta report
- [ ] Deliver Executive QBR & lock 6–12 month retention roadmap
