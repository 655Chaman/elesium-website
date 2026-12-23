# MODULE 19: Full-Stack Paid Media Playbook (Google AI Max/PMax, Meta Andromeda, LinkedIn B2B & ChatGPT Ads)

> **Who This Is For:** Digital marketing agencies, performance media pods, and SEO agencies adding profitable Week 1–4 paid demand capture while organic rankings compound.
> **Companion Tools:** `python3 factory.py paid --campaign examples/sample_paid_campaign.json --out-dir dist/paid`, `calculators/paid_media_roas_mer_calculator.html`.

---

## 1. The Dual-Engine Architecture: Demand Capture vs. Demand Creation

Top-performing agencies stop judging paid platforms inside isolated silos. Every client budget splits across two distinct jobs:

| Job | Channels | Primary Optimization Signal | Healthy Blended KPI |
|---|---|---|---|
| **Demand Capture** (High-Intent Ready Buyers) | Google Exact/Phrase Search, PMax (with guardrails), Bing Search, **ChatGPT Ads (`OAI-AdsBot`)** | Offline CRM Revenue / SQL Value (VBB) | Break-Even ROAS × 1.43+ |
| **Demand Creation** (In-Market Problem Awareness) | Meta Advantage+ / Andromeda, LinkedIn Thought Leader Ads, YouTube Shorts/In-Stream | Creative Hook Rate (>30%), Hold Rate (>12%), Cost/SQL | Blended MER `3.0x–5.5x` (Ecom) / LTV:CAC `≥ 3:1` (B2B) |

### Hard Economic Rule (Never Launch Without Unit Economics)
Calculate before spending $1:
- **Break-Even ROAS** = `1 ÷ Gross Margin` (e.g., 65% GM -> `1.54x` break-even; anything below loses cash on every order).
- **Target CPA (Lead-Gen / B2B)** = `AOV × Gross Margin × 0.70 × Lead-to-Close Rate`.
- **Never trust platform-reported ROAS in isolation.** If Meta claims `4.0x` and Google claims `3.5x`, verify total store/CRM revenue divided by total spend (**MER**).

---

## 2. Google Search, PMax & AI Max Guardrails (2026)

1. **Exact & Phrase BOFU Isolation:** Keep high-intent commercial keywords (`[service pricing]`, `[competitor alternative]`, `[capability for persona]`) separated from Brand terms and broad PMax campaigns so automated bidding doesn't cannibalize cheap branded conversions.
2. **Value-Based Bidding (VBB) + Offline Conversion Imports (OCI):** Never optimize PMax for raw newsletter signups or unqualified form fills. Pass closed-won CRM values back via Enhanced Conversions / sGTM.
3. **10/10 Message-Match Landing Page Parity:** Match Ad Headline 1 -> Destination `<h1>` -> Above-the-fold Answer Capsule + transparent pricing. Run `python3 factory.py paid` to assert every RSA headline `<= 30` chars and description `<= 90` chars.
4. **Negative Keyword Firewall Day 1:** Import `examples/negative_keywords_b2b.csv` (and generated `negative_keywords_google_ads_editor.csv`) before enabling spend to block jobs, cracks, freebies, tutorials, and student queries.
5. **Account Hygiene Cadence:**
   - **Daily (5 min):** Spend pacing, broken landing URLs (404s), CPA spikes > 2× target.
   - **Weekly:** Search Term Report pruning, winning/losing RSA asset swaps, auction insights check.
   - **Monthly:** Incrementality/holdout check, PMax placement exclusions, landing page CVR split test.

---

## 3. Meta Ads & The Andromeda Creative Diversity Framework

Modern Meta delivery uses **creative concepts as targeting**. Launching 12 identical static ads with tiny color tweaks collapses performance.

### Required Weekly Creative Test Matrix (4 Distinct Dimensions)
1. **Different Personas:** Founder vs Ops Director vs Finance Lead.
2. **Different Awareness Stages:** Unaware Scroll-Stop -> Problem Aware -> Solution Aware -> Most Aware Offer.
3. **Different Formats:** Founder Talking-Head (35s) + Screen Demo (45s) + Static Comparison Card + Proof Carousel.
4. **Different Proof Mechanisms:** Cost-of-inaction math, behind-the-scenes walkthrough, side-by-side "Old Way vs New Way", real verified customer metric.

*Use `engines/paid_media_architect.py` to generate a ready-to-shoot 12-concept matrix automatically.*

---

## 4. LinkedIn B2B & Thought Leader Ads

- **Why Thought Leader Ads Win:** Promoting real, unpolished practitioner posts from a founder/exec achieves lower CPC and higher dwell than corporate logo banners.
- **B2B Budget Split:** 60% High-Intent Remarketing + Bottom-of-Funnel Offers (Case studies, calculators, diagnostic scorecards) / 40% ICP Cold Awareness (exclude students, job seekers, competitors, tiny headcounts).
- **Direct Conversion Path:** Send clicks straight to interactive micro-SaaS calculators (`calculators/`) or gated-free honest pricing/comparison pages rather than cold 10-field demo forms.

---

## 5. ChatGPT Ads Readiness (`OAI-AdsBot`)

Verified December 2026 OpenAI crawler specification:
- OpenAI uses **`OAI-AdsBot/1.0`** (`https://openai.com/adsbot.json`) strictly to validate safety and landing-page relevance for pages submitted as ads on ChatGPT.
- `OAI-AdsBot` does **not** train generative foundation models.
- **Mandatory Check:** Confirm `robots.txt` explicitly allows `User-agent: OAI-AdsBot` (`python3 factory.py discovery`) and WAF rules do not trigger CAPTCHAs/Bot Fight Mode on ad landing pages.
