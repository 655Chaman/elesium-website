# MODULE 20: Analytics, GA4, Server-Side GTM, Consent Mode v2 & Attribution Architecture

> **Who This Is For:** Every digital marketing and growth agency inheriting broken client pixels, discrepant GA4 vs ad-platform conversions, and EEA/UK privacy requirements.
> **Companion Tool:** `python3 factory.py tracking --repo-root . --gtm-json examples/sample_gtm_container.json --json`.

---

## 1. Why Tracking Audits Win Agency Retainers Faster Than Any Pitch

Client-side pixels lose **20%–40% of real conversion signals** due to ad blockers, Safari ITP cookie caps, and missing consent banners. Fixing measurement before touching ad budgets immediately improves Smart Bidding accuracy AND proves technical competence in Week 1.

---

## 2. Google Consent Mode v2 — Non-Negotiable 4-Signal Spec

Every site collecting EEA, UK, or Swiss traffic must initialize **all four signals** via a certified Consent Management Platform (CMP) **before** advertising/analytics tags fire:

| Signal | Controls |
|---|---|
| `ad_storage` | Cookies used for advertising measurement & delivery |
| `analytics_storage` | Cookies used for analytics session & duration tracking |
| `ad_user_data` | Sending user data to Google for advertising purposes |
| `ad_personalization` | Personalized remarketing & audience lists |

### Agency Standard: Advanced Consent Mode (Not Basic)
- **Basic Mode:** Completely blocks Google tags until consent is granted (zero modeling data).
- **Advanced Mode:** Loads Google tags in a denied cookieless state immediately, transmitting anonymous pings so GA4/Google Ads can perform behavioral conversion modeling safely.
- **Weekly KPI:** Monitor **Consent Acceptance Rate** and inspect `gcd` query parameter integrity after any theme or CMP update.

---

## 3. Server-Side Tagging (sGTM) + First-Party Infrastructure

Deploy a cloud GTM container (`metrics.clientdomain.com` via CNAME first-party subdomain) to:
1. Mitigate Safari ITP cookie expiration on first-party measurement cookies.
2. Strip sensitive PII before forwarding payloads to downstream vendors.
3. Reduce client-side JavaScript blocking time (direct **INP & LCP win**!).
4. Run **Google Enhanced Conversions** (SHA-256 hashed email/phone/address) and **Meta Conversions API (CAPI)** reliably.

---

## 4. Meta CAPI + Pixel Deduplication (`event_id`)

Running both browser Pixel (`fbq`) and Server CAPI **without** a shared `event_id` double-counts every purchase/lead!
- **Browser Pixel:** `fbq('track', 'Lead', {value: 100, currency: 'USD'}, {eventID: uniqueEventId});`
- **Server CAPI:** Send identical `event_name: 'Lead'` and `event_id: uniqueEventId` within 48 hours.
- Verify **Deduplication Rate** and **Event Match Quality (target >= 7.0/10 for Purchase/Lead)** inside Meta Events Manager.

---

## 5. Clean GA4 Data Layer & Naming Hygiene

1. **Eliminate Event Sprawl:** Do NOT create `form_submit_pricing`, `form_submit_contact`, `form_submit_footer`. Emit **one** canonical event (`generate_lead`) with clean custom dimensions (`form_location`, `lead_tier`, `campaign_ref`).
2. **Never Leave Legacy `UA-` Tags:** Remove deprecated `UA-XXXXX-Y` snippets immediately.
3. **Eliminate Duplicate `G-` Tags:** Loading two identical GA4 Measurement IDs doubles pageviews and wrecks bounce/engagement metrics.
4. **Cross-Domain & Payment Referrer Exclusions:** Add `checkout.stripe.com`, `paypal.com`, `razorpay.com`, etc. to **Unwanted Referrals** so payment gateways don't steal conversion attribution from SEO or Paid Search!

---

## 6. Triangulated Attribution (Beyond Last-Click Lies)

Never rely on one single source of truth:
1. **In-Platform Signals (Daily Pacing):** Directional creative/bid optimization.
2. **GA4 + CRM Closed-Loop Revenue (Weekly):** Exact pipeline source (`utm_source`, `utm_medium`, `utm_campaign`, `utm_content` validated via `paid_media_architect.py`).
3. **Blended MER + Self-Reported "How Did You Hear About Us?" (Monthly/QBR):** Catches dark-social podcasts, Reddit, LinkedIn, Slack communities, and AI chat recommendations that pixels miss completely!
4. **Geo Holdout / Incrementality Tests (Quarterly at Scale):** True causal lift check for spend > $25k/mo.
