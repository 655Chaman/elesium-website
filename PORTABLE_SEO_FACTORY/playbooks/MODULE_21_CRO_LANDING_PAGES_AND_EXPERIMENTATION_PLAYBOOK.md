# MODULE 21: CRO, Landing Page Engineering & Statistical Experimentation Playbook

> **Who This Is For:** Agencies turning existing SEO & paid traffic into 1.5x–2.5x more revenue without spending a dollar more on ads or content.
> **Companion Tools:** `python3 factory.py cro --html page.html`, `python3 factory.py cro --ab ...`, `calculators/ab_test_significance_calculator.html`, `calculators/landing_page_cro_lift_calculator.html`.

---

## 1. The Highest-Leverage Revenue Math in Marketing

Doubling traffic takes **6–12 months** of SEO or **2× ad budget**. Lifting landing-page CVR from `1.8%` to `3.0%` cuts effective CAC by **40% permanently across every channel (SEO, GEO, Paid, Email, Social)**.

---

## 2. The 12-Point Deterministic Landing Page Tear-Down

Every high-value landing page must pass all 12 checks (`engines/cro_and_landing_auditor.py`):
1. **Single Outcome H1 (3–14 words):** State *who it is for + concrete outcome* — zero clever slogans.
2. **Above-the-Fold Primary CTA:** Visible on mobile & desktop without scrolling; strong verb + low commitment (`Get 1-Page Audit` beats `Submit`).
3. **Multiple Contextual CTA Touchpoints:** Repeat after proof, pricing, and FAQ.
4. **Low-Friction Form (`<= 5` fields):** Progressive 2-step forms beat intimidating 11-field corporate walls.
5. **Pricing Transparency / Anchors:** Pre-qualify budget early so sales calls aren't flooded with tire-kickers.
6. **Honest Risk Reversal:** Guarantee, staging shadow test, or no-lock-in cancellation right next to the CTA.
7. **Verifiable Proof Proximity:** Place real numbers, logos, or case metrics directly adjacent to conversion buttons.
8. **Objection & Non-Fit Block:** Answer top 4–6 real objections + `"Who this is NOT for"`.
9. **Mobile Viewport & Tap Physics:** Minimum 44×44px tap targets, zero horizontal overflow.
10. **Scannability (`FK Grade <= 13`):** 1–3 sentence micro-paragraphs, crisp bullets, scannable bold leads.
11. **Trust & Legal Footer Links:** Privacy Policy, Terms, and verifiable contact details (also required for Google/Meta ad approvals!).
12. **Zero-CLS Visual Reserves:** Explicit `width` / `height` on all `<img>` and `<svg>` elements.

---

## 3. Prioritizing Tests Without Guessing (PXL Framework)

Stop running random "button color" tests. Rank every hypothesis by evidence:
- **+2:** Above the fold?
- **+2:** Noticed within 5 seconds?
- **+1:** Adds/removes major element (not cosmetic tweak)?
- **+1:** Backed by session recordings / heatmaps?
- **+1:** Backed by user-testing / sales-call objection transcripts?
- **+1:** Backed by GA4 funnel drop-off analytics?
- **+1:** High-traffic money page?
- **+1:** Low engineering effort (< 2 days)?

---

## 4. Statistical Discipline (Avoiding False Winners)

1. **Pre-Plan Sample Size FIRST:** Run `python3 factory.py cro --sample-size --baseline 0.03 --mde 0.20` before launching. Never peek early and stop the day a test hits `p = 0.04` ("peeking inflation").
2. **Run Full Business Cycles:** Minimum **2 full weeks** (14 days) so weekday vs weekend traffic patterns balance out.
3. **Mandatory SRM Check (`Sample Ratio Mismatch`):** If a 50/50 split delivers 5,180 vs 4,820 visitors (`chi2 > 10.83`, `p < 0.001`), **throw out the test result immediately** — a broken redirect, bot filter, or tracking script corrupted the experiment!
4. **Ship Only Verified Winners + Log Learnings:** Maintain an Experiment Log (`Hypothesis | Start/End | Primary Metric | Lift | CI 95% | Decision | Next Iteration`) to prove scientific rigor in every QBR.
