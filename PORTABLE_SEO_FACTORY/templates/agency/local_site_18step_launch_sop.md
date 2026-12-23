# 18-Step AI Local SEO / Digital Lead Asset Launch SOP (Tool-Agnostic)

> Use this printable delivery checklist for every Rank & Rent (DTB) or Pay-Per-Lead (PPL) site build. Zero vendor lock-in.

## Phase 1: Choose & Find
- [ ] **Step 1 — Pick Monetization Strategy:** `DTB` (monthly exclusive renter: phone + form + text) OR `PPL` (call network: **strictly call-only, zero forms/email, compliance disclaimer**).
- [ ] **Step 2 — (PPL Only) Pre-Verify Live Coverage:** Check `whole_city_covered` (`covered_zips == total_zips`), `population` (`20K–60K` sweet spot for safe towns), payout vs US average, and competition tier (`E/M/H`) via `python3 factory.py rank-rent --ppl-offers <file>`.
- [ ] **Step 3 — Score Niche & EMD:** Run `python3 factory.py rank-rent --candidates <file> --preset <operator_openings|team_targets|organization_opps|premium_professions>`. Remove `"near me"`, `"job"`, `"jobs"`, `"companies"`. Verify `Kill Score >= 60`, `ad_comp >= 0.05`, and Page-1 replaceable slots.
- [ ] **Step 4 — Register Domain:** Secure clean `.com` / `.net` EMD, partial-match, or vetted aged/auction domain (`~$12–$15/yr`).
- [ ] **Step 5 — Import Competitor Keywords:** Pull competitor ranking CSV (with `volume`, `cpc`, `intitle`, `inurl`, `kd`) and prepare `ai_seo_cluster_planner.py` input.

## Phase 2: Tracking First (Day-One Attribution)
- [ ] **Step 6 — Provision Your Own Tracking Line:** Always place **your own** tracking phone number (local area code if available, nearby area code or toll-free fallback — never the renter's or network's number).
  - `PPL`: route inbound calls directly to the approved network tracking line; skip forms.
  - `DTB`: route calls to renter (or yourself pre-lease), attach JS form + SMS text widget, and **verify email/SMS notifications are turned ON so submissions are never dropped**.

## Phase 3: Cluster, Optimize & Build
- [ ] **Step 7 — Confirm Business Info & Schema Inputs:** Legal/display name, city, state, phone, address/geo coords, email (`DTB` only), state license # + official registry URL.
- [ ] **Step 8 — Brand Assets & Authentic Visuals:** Generate crisp logo + palette; prepare authentic team, crew, truck, and completed-job images (with descriptive alt tags).
- [ ] **Step 9 — Review Plan Settings:** Choose tight microsite coverage (`main service` + `4–6` distinct modifiers); mount tracking script in `<head>` with `defer`.
- [ ] **Step 10 — Run Tight Semantic Clustering:** `python3 factory.py cluster --input <kw.csv> --out-dir dist/plan`. Exclude off-niche terms into the unassigned tray. Homepage owns the exact EMD keyword.
- [ ] **Step 11 — Verify Titles, Nav & Cannibalization:** Keep menu labels **1–3 words**, omit `"Home"` from nav (logo links `/`), confirm **0** subpage H1/title cannibalization conflicts, verify lowest-ratio keyword leads `<title>` with unused Keyword-Cloud modifiers.
- [ ] **Step 12 — Build Site & AI-Visibility Files:** `python3 factory.py dla-site --spec dist/plan/site_plan.json --out-dir dist/site` (outputs HTML pages, `LocalBusiness`/`Service`/`BreadcrumbList` JSON-LD, `robots.txt` with `Content-signal`, `llms.txt` v2.1, `llms-full.txt`, `agent.json`, `sitemap.xml`).
- [ ] **Step 13 — Polish & Trust Check:** Verify sticky mobile tap-to-call bar, embedded Google Map + `"Open in Google Maps"` link, license registry link, zero AI slop (`factory.py slop --strict`), and form embed on `DTB` Contact page.

## Phase 4: Publish, Submit & Monitor
- [ ] **Step 14 — Deploy Hosting, DNS & SSL:** Cloudflare DNS + HTTPS + compression headers (`factory.py ci`).
- [ ] **Step 15 — Initialize Dual-Line Rank Tracking:** Log clean naked-IP tracker rank AND absolute visual rank (below paid ads + Map Pack) for homepage + subpage winners.
- [ ] **Step 16 — Submit GSC + Bing + IndexNow:** Connect Search Console, submit `sitemap.xml`, ping IndexNow key, wait ~48h for baseline GSC impressions.
- [ ] **Step 17 — Optional URL Inspection:** Test Live URL & Request Indexing for priority money pages if rapid debut is desired.
- [ ] **Step 18 — Monitor Backward Funnel & Drip Links Safely:** Run `python3 factory.py lead-diag --input <metrics.json>`. Wait out initial "Google dance" fluctuations (`DANCE_UNSTABILIZED`); verify tracker + GSC agreement; send test lead/form; then drip **1 link at a time** maintaining `1 exact : 2 LSI : 1 bare URL : 1 generic` and log deltas in `templates/agency/link_impact_log_template.csv`!
