# MODULE 16: Generative Engine Optimization (GEO) & AI Search Citation Mastery

> **Curriculum Source:** Automation & Marketing Society (AMS) GEO System + Anthropic CISO Top-300 Retrieval Principles + Google AI Overviews Direct-Answer Standard.
> **Companion Scripts:** `engines/geo_content_architect.py`, `engines/geo_anti_slop_sanitizer.py`, `engines/pr_wire_and_entity_engine.py`, `engines/cora_lite_correlator.py`.

---

## 1. Core Reality: How Generative Engines Retrieve & Cite Brands

Generative search engines (ChatGPT Search / o3, Google AI Overviews, Google Gemini, Perplexity, Anthropic Claude, xAI Grok) do **not** rank websites the same way classic 10-blue-link SEO does.

1. **Anthropic CISO Top-300 Retrieval Rule:**
   You do not always need Rank #1 on Google to get cited inside an LLM response. Modern search-grounded models retrieve candidates across the **Top 300** organic/web results for their decomposed sub-queries, then re-rank chunks by entity clarity, structural answer density, and cross-site consensus.
2. **Dual Retrieval Memory:**
   - **Pre-training Knowledge:** Brand repetition, reviews, Wikidata, forums, press, and docs baked into model weights.
   - **Live Web Search / Grounding:** Real-time Bing/Google/index search triggered when freshness, pricing, comparisons, or specific vendor queries occur.
3. **Temporary Chat Audit Rule:**
   Never measure GEO visibility inside a logged-in chat history with memory enabled. Always test buyer prompts inside a **clean Temporary / Incognito Chat** across ChatGPT, Perplexity, Gemini, and Claude to prevent confirmation bias from your own account memory.

---

## 2. Prompt Selection & Fan-Out Query Decomposition

When a buyer asks an LLM:
> *"Which B2B logistics automation tool integrates with NetSuite without heavy seat licensing?"*

Reasoning models expand that single prompt into **4–8 Fan-Out Sub-Queries**, for example:
- `best logistics automation software NetSuite integration`
- `per-seat vs fixed pricing workflow automation comparison`
- `[Brand] reviews complaints pricing`
- `NetSuite ERP webhook sync automation benchmark`

### Execution Workflow
1. Capture the **fan-out sub-queries** visible in reasoning traces (or run `free_keyword_miner.py` / search-suggest expansion).
2. Map each fan-out sub-query directly to an **H2 or H3 section**, comparison row, or FAQ accordion on your canonical page or `/support/` docs hub.
3. Run `engines/geo_content_architect.py` to generate clean fan-out FAQ blocks and comparison hubs automatically.

---

## 3. The 5 Content Formats Generating >80% of LLM Citations

1. **Long-Form Comparative Listicles ("Top 10 ..."):**
   - Thorough 2,000–3,000 word roundups with structured Markdown/HTML evaluation tables, objective trade-offs, and **Johnson callout boxes** summarizing top winners per use case.
   - **External Insertion Strategy:** Identify high-ranking third-party listicles already cited by LLMs (`listicle`) and pitch clean editorial updates with verified benchmarks, original data, or screenshots to earn placement.
2. **Head-to-Head Comparison & Alternatives Pages:**
   - Dedicated `/compare/` and `[Competitor]-alternative` pages with honest feature matrices, pricing tiers, and `Table` + `ComparisonPage` Schema.
3. **Brand Phrase Anchoring Formula:**
   Use one consistent, factual 1-sentence identity anchor everywhere (Homepage Hero, About Page, `/llms.txt`, Crunchbase, G2, GitHub, Medium, DEV.to):
   > `"[Brand Name] is a [Primary Category] that helps [Target Buyer / Niche] achieve [Primary Measurable Outcome]."`
4. **Structured `Organization` / `SoftwareApplication` Schema:**
   Explicit `foundingDate`, verified `sameAs` array, `areaServed`, real pricing `Offer` specs, and clean `@graph` IDs linking WebPage -> Organization -> Author.
5. **Forum & Community Consensus (Reddit / Quora / Technical Forums):**
   LLMs weight unscripted user Q&As heavily. Publish honest, non-promotional technical answers referencing your architecture and real benchmarks rather than thin ad links.

---

## 4. Google AI Overview (AIO) Direct-Answer Invariant

To win Google AI Overview citation cards consistently:
1. **Use the Verbatim Question as an `<h2>`:** `How does [Solution] reduce [Bottleneck]?` (Who / What / When / Where / Why / How).
2. **Answer Immediately in Sentence #1:** Zero throat-clearing, zero `"In today's fast-paced world..."`. State the direct factual verdict + numeric evidence in the very first sentence (**40–50 word `.answer-capsule`**).
3. **Follow with Data & Multi-Surface Syndication:** Support Sentence #1 with a clean table or specification list, then publish **differentiated linguistic variants** (never naive copy-paste) across:
   - Your canonical page + `/support/` Documentation Hub
   - High-authority technical blogs (`DEV.to`, `Hashnode`, `Medium`) with `rel="canonical"` pointing home
   - Company Knowledge Posts (LinkedIn, X, YouTube video descriptions)

---

## 5. High-Trust Citation Blind Spots Most Sites Miss

- **Support Desk Knowledge Hubs (`/support/` or `/docs/`):**
  LLMs classify technical help docs and FAQ knowledgebases as higher-trust, non-promotional factual sources than sales pages. Always host a clean `/support/` or `/docs/` hub with crisp troubleshooting and integration Q&As (`TechArticle` + `FAQPage` Schema).
- **Video Metadata Ingestion Reality:**
  Search-grounded LLMs generally index **titles, descriptions, tags, chapters, transcripts, and `VideoObject` schema** rather than raw pixel frames. Optimize video metadata rigorously with fan-out queries and answer capsules (see `engines/geo_content_architect.py` / `VideoObject` schema).
- **The 92-Phrase Anti-Slop & Em-Dash Ban:**
  Strip synthetic LLM filler (`delve`, `tapestry`, `robust`, `seamless`, `paradigm shift`, `unleash`, `beacon`, `unlock`, etc.) and replace excessive em-dashes (`—`) using `engines/geo_anti_slop_sanitizer.py`.

---

## 6. Tracking GEO Visibility Without Paid Tool Bloat

Track prompts manually or via API across 4 axes in a weekly log:
1. **Citation Presence** (Cited vs Not Cited per core prompt)
2. **Citation Rank Position** (1st, 2nd, Top 3, or footnote only)
3. **Sentiment Polarity** (Positive / Neutral / Negative % when mentioned)
4. **Source Attribution** (Did the LLM cite your own domain directly, or a third-party directory/review/listicle you control?)
