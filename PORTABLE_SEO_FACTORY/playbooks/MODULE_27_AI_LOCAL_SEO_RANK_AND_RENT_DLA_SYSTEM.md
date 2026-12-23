# MODULE 27: AI Local SEO, Rank & Rent & Digital Lead Asset Operating System (FBR|R Framework)

> **Purpose:** Adds the complete **Digital Lead Asset (DLA)**, **Rank & Rent (Direct-to-Buyer / DTB)**, and **Pay-Per-Lead (PPL)** revenue model alongside traditional agency retainers — ideal for SEO agencies building owned cash-flowing lead properties, flipping digital assets, or onboarding local clients with zero-risk proof.
> **Companion Tools:** `python3 factory.py rank-rent`, `python3 factory.py cluster`, `python3 factory.py dla-site`, `python3 factory.py ai-seo-kit`, `python3 factory.py lead-diag`, `calculators/rank_and_rent_dla_calculator.html`, `calculators/local_lead_funnel_cvr_calculator.html`, `templates/agency/local_site_18step_launch_sop.md`, `templates/agency/link_impact_log_template.csv`, `templates/agency/rank_and_rent_lease_agreement.md`, `templates/agency/rank_and_rent_gbp_upsell_script.md`. See **`MODULE_28`** for the deep-dive pipeline, AI Overviews citation rules, and backward conversion OS.

---

## 1. The FBR|R Framework & Two Revenue Paths

**Find → Build/Buy → Referrals | Revenue → Scale**

| Path | Who Receives Leads | Page Rules | Sales Friction | Control & Margin |
|---|---|---|---|---|
| **Path 1: Direct to Buyer (DTB / Rank & Rent)** | Exclusive monthly lessee (local business owner) | **Phone + Form + Text Widget** | Moderate (you lease *existing live calls*, not promises) | Highest margin & full relationship |
| **Path 2: Pay Per Lead (PPL)** | Approved PPL call network | **STRICTLY CALL-ONLY (no forms, no email)** + required compliance line | **Zero sales calls / zero invoices** | Lower control; **must verify live offer BEFORE buying domain** |

*Pro Move:* Launch on **PPL first** when testing a niche/city, confirm call quality and payout, then transition the proven asset to a higher-margin **DTB monthly lease** (or flip the mature site for **24×–36× monthly income**). Always place **your own call-tracking number** on every site — never the renter's or network's number!

---

## 2. Finding Winners: Kill Score (`0–100`) & "Chink in the Armor" Method

Run `python3 factory.py rank-rent --candidates examples/sample_rank_rent_niches.json --preset team_targets --ppl-offers examples/sample_ppl_offers.json --out-dir dist/rr --json`.

*Quick Discovery Presets:* `operator_openings` (`200–1K`, `$5–$25`), `team_targets` (`300–1.2K`, `$15–$45`), `organization_opps` (`140–1.2K`, `$30–$85`), `premium_professions` (`100–2.5K`, `$50+`). Always pair `intitle/vol` with `inurl/vol` and verify `whole_city_covered` on PPL offers before buying any domain!

1. **Market-Sized Volume Bands (Plus High-Ticket Exception):**
   - Small town: `200–500` monthly searches
   - Mid-sized city: `500–800` monthly searches
   - State capital / major metro: `800–1,200` monthly searches
   - **High-Ticket Commercial Exception (`140–480/mo`):** Commercial niches (e.g., commercial plumbing, industrial roofing, remediation) close at `$5k–$50k+` per job — just `1–2` closed deals/mo effortlessly justifies a `$1,000–$2,500/mo` lease.
2. **CPC Profitability Proxy & Paid-Ads Reality Check Formula:**
   - `~$10`: lower-ticket maintenance / tree care
   - `$30+`: roofing, plumbing, water damage, contractors
   - `$50+`: legal, cosmetic/surgical, insurance, mortgage
   - **Sales Anchor Formula (`rank_rent_niche_scorer.py` computes this automatically):**
     - `Est. Paid CPL = CPC ÷ Conversion Rate` (assume strong `20%` landing-page CVR = 5 clicks/lead)
     - `Est. Paid CAC (Cost/Job) = CPL ÷ Close Rate` (assume `25%` close rate = 4 leads/job)
     - *Example:* At `$24–$85` CPC, a local contractor pays **`$480–$1,700` per booked job** on Google Ads. An exclusive flat monthly lease looks instantly underpriced.
3. **Advertiser Competition Floor (`>= 0.05`):** Near-zero advertiser competition signals no commercial urgency.
4. **Page-1 Replaceability ("Chinks in the Armor"):**
   - **Pattern 1 — Directory Placeholders:** Angi, BBB, Yelp, YellowPages, Thumbtack, HomeAdvisor ranking **without** the exact keyword in `<title>` and only `0–5` page-level links.
   - **Pattern 2 — Unfocused Locals:** Local business sites (even DA/PA 20–40) **not** targeting the exact service+city phrase in `<title>` or H1. Clarity beats raw authority on weak page-1 SERPs.
   - **Inner-Page & Word-Order Precision Check:** When manually inspecting Page 1, highlight **exact-phrase matches** separately from scattered individual words:
     - Inner pages ranking on Page 1 with `0–3` page-level links are especially weak replaceable signals.
     - **Exact word order** (`"SEO Maui"` vs `"Maui SEO"`), **plural vs singular** (`"concrete driveways"` vs `"concrete driveway"`), and **TLD `.co` vs word `"co"` inside `.com/.net`** all materially change competition.
     - *Bonus Pull:* Ranking cleanly for a long-tail EMD frequently pulls in the high-volume short-tail head term automatically once aged and trusted.

---

## 3. STOP Targeting "Near Me" Keywords (Keyword-Cloud Title Formula)

`"Near me"` is a **proximity signal**, not a keyword — Google resolves location automatically. Wasting `<title>` characters on `"near me"` crowds out real buyer-intent modifiers.

**Exact Formula:**
1. Pull buyer-intent phrases (strip `"near me"`, `"job"`, `"jobs"`, `"companies"`).
2. Calculate **`intitle_results ÷ monthly_search_volume`** for every phrase (e.g., `0.08` beats `0.60`!).
3. Lead `<title>` with the **lowest-ratio winner**.
4. Fill the back half with unique unused **Keyword-Cloud** modifiers (e.g., `Plumbing Company [City] | Expert Plumber & Contractor`) — zero repeated city name, zero wasted characters.

---

## 4. Exact Match Domains (EMDs) & Anchor-Text Discipline

EMDs do **not** get penalized because of aggressive *on-site* optimization — they get tripped by **over-anchored external backlinks** (Penguin), because the keyword is *already* in domain, URL, citations, and natural mentions.

**Disciplined 5-Link EMD Portfolio Ratio:**
- `1×` **Exact Match** anchor (strongest link)
- `2×` **LSI / Keyword-Cloud** anchors (strong links)
- `1×` **Bare URL** anchor (weaker link)
- `1×` **Generic / Junk** anchor (`click here`, `website` — weakest link)

Validate every link plan via:
`python3 factory.py rank-rent --check-anchors --domain example.com --keyword "..." --anchors "..."`

### Stabilization, Drip-Link & Client-Safe Reporting Rules
- **Expect the Debut & Dance:** Fresh well-structured EMDs on weak SERPs often debut quickly (sometimes in 3–4 days on clean naked-IP trackers), then bounce wildly across data centers (even dropping out of the top 100 and returning). **Wait for stabilization before building links.**
- **Time Is a Ranking Factor:** A clean EMD left untouched with **0 backlinks** frequently climbs steadily over months purely through aging and exact topical relevance. Never panic-blast links early.
- **Drip One Link & Measure:** Add **1 link at a time**, wait for it to index and stabilize, and log the exact rank delta. Track **both Organic Rank and Absolute Visual Rank** (which sits below paid ads and the GBP Map Pack).
- **Client-Safe Link Reporting:** When updating renters/clients, report **link event + indexation date + rank movement** (e.g., *"Link #1 indexed → +4 positions"*) **without exposing raw private link URLs**.
- **Free-Trial Lead Warning:** When offering free trial calls to close a DTB renter, qualify inbound calls first — never blindly give away a `$50k–$1M` commercial RFP call for free before locking in a signed lease or per-deal fee.

---

## 5. Organic-First, GBP-Upsell Rule (Zero Client-Blowup Risk)

Never start a new Rank & Rent renter solely on a Google Business Profile (GBP/GMB) listing — verification friction and overnight suspensions wipe out client trust immediately.
1. **Foundation:** Build **Organic SEO** (+ optional low-spend Paid Ads valve) first on a real website you own.
2. **Upsell:** Once stable leads flow and the client trusts you, pitch GBP strictly as a **permission-based performance amplifier** using `templates/agency/rank_and_rent_gbp_upsell_script.md`.

---

## 6. 18-Step Portable DLA Launch Checklist (Full Printable Version: `templates/agency/local_site_18step_launch_sop.md`)

1. Select monetization path (`DTB` vs `PPL`).
2. *(PPL only)* Confirm active offer, `whole_city_covered` ZIPs, `20K–60K` town safety, and call payout via `rank-rent --ppl-offers` **before** buying domain.
3. Score candidate keywords (`Kill Score 0–100`, `--preset`, `intitle/vol` + `inurl/vol`) & verify EMD/partial-match availability.
4. Register clean `.com` / `.net` domain (`~$12–$15/yr`).
5. Provision **your own** call-tracking phone number (+ JS form/SMS text widget for `DTB` only with **notifications enabled**; **skip forms/email/SMS on `PPL`**).
6. Run `factory.py ai-seo-kit` (one command: competitor CSV -> tight 5–7 page cluster plan with unique-word depth sizing & 1–3 word nav labels omitting `"Home"` -> AI-visibility microsite with `data-rag-chunk` answer capsule, embedded Google Map, Schema v30.1, `robots.txt` `Content-signal`, `llms.txt` v2.1, `llms-full.txt`, and `agent.json`!).
7. Replace placeholder photos with authentic crew/truck/jobsite visuals + link public state license # to official registry; run Anti-Slop (`factory.py slop --strict`) + Schema AST + CRO gates.
8. Deploy Cloudflare DNS + SSL + compression headers (`factory.py ci`); connect GSC + Bing + IndexNow; run test call/form.
9. Run `factory.py lead-diag` backward funnel & dual-line rank check (`naked-IP` vs `GSC` within `<= 3` spots) — wait out debut volatility before dripping **1 link at a time** (`1 exact : 2 LSI : 1 URL : 1 junk`), logging deltas in `templates/agency/link_impact_log_template.csv`!
10. Scale winning blueprints into adjacent cities/services, add Paid Ads valve for day-1 proof, or flip mature assets at `24×–36×` monthly net income.
