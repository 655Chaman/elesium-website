# MODULE 22: Email Lifecycle, Bulk-Sender Deliverability & Cold Outbound Operations (2026)

> **Who This Is For:** Marketing agencies running Klaviyo/HubSpot lifecycle retention AND B2B agencies building safe cold audit outbound pipelines.
> **Companion Tools:** `python3 factory.py email --audit-dns ...`, `python3 factory.py email --brand ... --out-dir dist/email`, `calculators/email_cold_outbound_roi_calculator.html`.

---

## 1. Mandatory 2026 Bulk-Sender Deliverability Rules (Gmail, Yahoo, Outlook)

Domains sending `>= 5,000` messages/day (cumulative across **all subdomains**!) to consumer providers are permanently classified as bulk senders. Enforce these rules on **every** client sending domain regardless of volume:

| Requirement | Exact Standard | Failure Consequence |
|---|---|---|
| **SPF** | Valid single `v=spf1 ... ~all` (or `-all`) TXT record (max 10 DNS lookups) | Softfail / spam folder |
| **DKIM** | Cryptographic signature (`>= 2048-bit` recommended; `1024-bit` floor) | Rejects / spoofing flag |
| **DMARC** | `_dmarc.domain.com` TXT (`p=none` minimum; ramp to `p=quarantine`/`p=reject`) + aligned `From:` domain | Hard SMTP rejection |
| **RFC 8058 One-Click Unsubscribe** | `List-Unsubscribe` + `List-Unsubscribe-Post: List-Unsubscribe=One-Click` honored within **48 hours** | Gmail/Yahoo bulk throttling |
| **Spam Complaint Rate** | **Hard ceiling: `< 0.30%`** (Recommended operating target: **`< 0.10%`**) | Severe inbox placement drop |
| **Hard Bounce Rate** | Keep `< 2.0%` via pre-send verification | Domain reputation burn |
| **FCrDNS & TLS** | Matching forward/reverse PTR DNS + TLS encryption | Blocked SMTP connections |

---

## 2. Cold Outbound Infrastructure Rules (Agency Lead-Gen)

1. **Never Send Cold Email From the Main Corporate Domain:** Register secondary lookalike domains (e.g., `getbrand.com`, `trybrand.com`) with valid redirects to the primary domain.
2. **Inbox Volume Cap:** Warm new inboxes for 2–3 weeks; cap live cold volume at **30–50 sends/inbox/day** max (use `calculators/email_cold_outbound_roi_calculator.html` to size inbox count cleanly).
3. **Plain-Text First:** Strip heavy tracking pixels, image attachments, and multiple links in Touch 1. One verified audit observation + low-friction yes/no CTA outperforms long sales pitches.
4. **Always Honor Opt-Outs & Local Privacy Laws:** Respect CAN-SPAM, GDPR/PECR legitimate-interest/consent rules, and regional laws cleanly.

---

## 3. High-Margin Lifecycle Retention Flows (E-Commerce & SaaS)

Every digital marketing agency should install these 6 automated flows in Days 1–30 (often generating **20%–35% of total client revenue** on autopilot):
1. **Welcome / Lead Magnet Series (3–4 emails):** Deliver value immediately -> clarify positioning -> best proof -> low-friction offer.
2. **Browse / Pricing Page Abandonment (2 emails):** Triggered for high-intent non-converters with objection clarity.
3. **Cart / Checkout / Onboarding Drop-Off (3 emails):** Helpful reminder -> FAQ/risk reversal -> deadline/assistance offer.
4. **Post-Purchase / Client Onboarding (4 emails):** Confirm win -> quick-start checklist -> surprise tip -> referral/review ask.
5. **Review Velocity Trigger (1 email + 1 SMS):** Trigger right after peak satisfaction moment (fuels GBP Local Pack & Trust signals!).
6. **Sunset & Winback Flow (2 emails + unengaged pruning):** Protect sender reputation by suppressing 90–120 day non-openers cleanly.
