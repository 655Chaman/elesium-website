# MODULE 26: Verified 2026 Agentic Web, AI Search Standards (`llms.txt` v2.1, `Content-Signal`, `OAI-AdsBot`, WebMCP & Bing AI Performance)

> **Verified Live Against Official Public Specs (December 2026):** `llmstxt.org`, `developers.openai.com`, `docs.perplexity.ai`, `indexnow.org`, `schema.org` v30.1, `web.dev`, `developers.cloudflare.com`, Bing Webmaster Tools AI Performance, and Google Search Central.
> **Companion Tools:** `python3 factory.py discovery`, `python3 factory.py schema`, `python3 factory.py rag-probe`, `python3 factory.py mcp`.

---

## 1. `llmstxt.org` Specification — v2.1 (November 2026 Updates)

Older 2024/2025 guides teach outdated conventions. Official **v2.1** rules:
1. **Required:** Only **one H1 (`# Site Name`)** is strictly required, followed by a `> Summary` blockquote.
2. **New `Base URL:` Header:** Place `Base URL: https://domain.com/` in the top section so agents resolve relative Markdown links cleanly.
3. **Removed Conventions:** The old special `## Optional` section rule was **dropped in v2.1 (Nov 2026)**, and `llms_txt2ctx` was **removed in v2 (Aug 2026)**.
4. **Clean Markdown Twins + Discovery:** Serve `/path/page.md` (or `/path/index.md`) alongside HTML and advertise via HTTP `Link:` header or HTML `<link>`:
   ```http
   Link: </docs/page.md>; rel="alternate"; type="text/markdown", </llms.txt>; rel="describedby"
   ```
5. **Honest SEO Note:** Google clarified standard search indexing does **not** grant direct ranking boosts solely for having `llms.txt` — its power is **agentic retrieval, RAG ingestion, coding assistants, and clean entity grounding**.

---

## 2. Official 2026 AI Crawler Matrix (Training vs Search vs User-Fetch vs Ads)

Never block `"all AI bots"` blindly — doing so kills live citations in ChatGPT Search, Perplexity, and Claude while solving nothing about training!

| Vendor | Token | Purpose | Respects `robots.txt`? | Official IP List |
|---|---|---|---|---|
| **OpenAI** | `OAI-SearchBot` | ChatGPT Search indexing & citations | Yes (~24h) | `https://openai.com/searchbot.json` |
| **OpenAI** | `OAI-AdsBot` | **ChatGPT Ads** safety & landing-page validation (no training!) | Yes | `https://openai.com/adsbot.json` |
| **OpenAI** | `GPTBot` | Foundation-model **training** | Yes | `https://openai.com/gptbot.json` |
| **OpenAI** | `ChatGPT-User` | User-initiated live fetch (Custom GPTs / browsing) | May not apply | `https://openai.com/chatgpt-user.json` |
| **Anthropic** | `Claude-SearchBot` | Live Claude search / citation indexing | Yes | Official docs |
| **Anthropic** | `ClaudeBot` | Model training / development | Yes | Official docs |
| **Anthropic** | `Claude-User` | User-initiated fetches | User-triggered | Official docs |
| **Perplexity** | `PerplexityBot` | Search indexing & citations (NOT model training) | Yes (~24h) | `https://www.perplexity.ai/perplexitybot.json` |
| **Perplexity** | `Perplexity-User` | On-demand user query fetches | Generally ignores | `https://www.perplexity.ai/perplexity-user.json` |
| **Google** | `Googlebot` | Classic Search + AI Overviews / AI Mode grounding | Yes | Official Google JSON |
| **Google** | `Google-Extended` | Controls Gemini training/grounding opt-out (separate from Search) | Yes | Official Google docs |

*Cloudflare WAF Gotcha:* Standard **Bot Fight Mode** cannot be skipped with custom WAF Allow rules — verify verified AI search bots aren't inadvertently challenged on high-value public pages!

---

## 3. Cloudflare `Content-Signal` & Markdown for Agents (Nov 2026)

- **Managed `robots.txt` Directive Syntax:**
  ```txt
  User-Agent: *
  Content-signal: search=yes, ai-input=yes, ai-train=no, use=reference
  Allow: /
  ```
  - `search`: classic search indexing & results
  - `ai-input`: RAG / real-time grounding answers
  - `ai-train`: model training / fine-tuning
  - Optional `use=` extension: `immediate` (no storage), `reference` (index/excerpt/link back), `full` (summarize/reproduce)
- **Markdown for Agents (`Accept: text/markdown`):**
  - Responds with `content-type: text/markdown; charset=utf-8`, `vary: accept`, `x-markdown-tokens: <count>`, preserves JSON-LD as a fenced `json` block at bottom (6 MiB decompressed HTML limit).
  - **CRITICAL:** If your origin omits the `content-signal` header, Cloudflare defaults converted Markdown responses to `ai-train=yes, search=yes, ai-input=yes` — always emit an explicit origin policy header!

---

## 4. IndexNow Exact Protocol + Bing Webmaster Tools AI Performance

- **IndexNow Endpoint:** `POST https://api.indexnow.org/indexnow` (`application/json; charset=utf-8`), up to **10,000 URLs/batch**.
- **Key Rules:** **8–128 characters** (`a-z`, `A-Z`, `0-9`, `-`), hosted at `https://domain/{key}.txt` (or scoped subpath via `keyLocation`).
- **Status Codes:** `200` (submitted), `202` (accepted, key validation pending), `400` (bad format), `403` (invalid key), `422` (host mismatch/invalid schema), `429` (rate limit).
- **Bing AI Performance Report (2026):** First-party tracking for **Total Citations, Average Cited Pages, Grounding Queries, Query-to-Page Mapping, Topics, and Citation Share** across Microsoft Copilot & Bing AI summaries. Remember: Google does **not** participate in IndexNow; use sitemaps + Search Console URL Inspection for Google.

---

## 5. Schema.org v30.1 (Sept 16, 2026) & Verified Google Retirements

- **STOP Selling Retired Types (Exact Google Search Central Dates):**
  - **`FAQPage`**: Restricted Aug 8, 2023; **stopped appearing in Google Search May 7, 2026**; docs removed **June 15, 2026**.
  - **`PracticeProblem`**: Deprecated Nov 5, 2025; removed from GSC/docs **January 6, 2026**.
  - **`CourseInfo`, `ClaimReview`, `EstimatedSalary`, `LearningVideo`, `SpecialAnnouncement`, `VehicleListing`**: Removed **September 9, 2025** (`SpecialAnnouncement` deprecated July 31, 2025; note `Book actions` deprecation banner was removed Nov 5, 2025).
  - **`Sitelinks Search Box` (`nositelinkssearchbox`)**: Visual box removed **Nov 21, 2024**; docs removed **Nov 29, 2024**. (`WebSite` Site Names remain supported.)
  - **`HowTo`**: Deprecated desktop & mobile **Sept 13, 2023**.
  - **`noarchive` meta directive**: Retired **Oct 2, 2024**.
  - **`GraphicNovel`**: Deprecated in Schema.org v29.4 (use `SequentialArt`).
- **Google Search Central AI Controls (Verified Nov–Dec 2026):**
  - **AI Optimization Guide** consolidated **Dec 2, 2026** (`/search/docs/fundamentals/ai-optimization-guide`) + **GSC Search Generative AI Control** added **Nov 24, 2026** + **GSC Generative AI Performance Report** (**Dec 1, 2026**).
  - **Snippet/AI Input Controls:** `nosnippet`, `max-snippet:[N]`, and boolean HTML **`data-nosnippet`** (valid only on `<span>`, `<div>`, `<section>`) directly govern **AI Overviews & AI Mode** content input grounding.
  - **`Google-Extended`** governs Gemini training & non-Search AI products (does **not** affect Google Search or AI Overviews/AI Mode). **`GoogleOther`** covers non-Search R&D crawls.
  - **Upcoming `user-agent: __usage_ai-training`** (IETF AIPREF token announced **Oct 30, 2026** for early 2027).
  - **Important Compliance Note:** Google explicitly clarified **June 15, 2026** that `llms.txt` is ignored by Google Search, and **May 15, 2026** that mass-generating thin pages strictly to chase fan-out queries violates **scaled content abuse** policies. Always lead with genuine value!
- **25 Supported Search Gallery Types / High-Value Modern Types (2025–2026):**
  - `ProductGroup` + `hasVariant` + `MerchantReturnPolicy` + `OfferShippingDetails` + `DigitalProductPassport` (v30.1 EU DPP!) + `consumerNotice` + `isOftenBoughtWith` + `minimumOrderValue`
  - `ProfilePage` + `Person` + `Credential` (v30.0 — E-E-A-T authority!)
  - `Article`, `Breadcrumb`, `Discussion forum`, `Event`, `Job posting`, `Local business`, `Organization`, `QAPage`, `Review snippet`, `Software app`, `VideoObject`, `OnlineMarketplace`, `ConferenceEvent`, `InstantaneousEvent`, `OperatingSystem`, `RuntimePlatform` (`Dataset` is Dataset Search only).

---

## 6. WebMCP, A2A Agent Cards & Local MCP Server

- **WebMCP (`document.modelContext.registerTool`):** Lets pages expose live browser-side tools (`search_products`, `get_service_pricing`, `add_to_cart`) directly to embedded browser agents while preserving session state. Starter snippet generated by `python3 factory.py discovery`.
- **A2A Discovery (`/.well-known/agent.json`)** + **`/.well-known/security.txt`** generated automatically.
- **Local Agency MCP Server (`python3 factory.py mcp`):** Exposes **10 callable agency tools** over stdio JSON-RPC 2.0 directly to Claude Code, Cursor, Gemini CLI, Codex, Windsurf, and Antigravity — zero pip installs!

---

## 7. Core Web Vitals Exact Targets (web.dev 2025–2026, 75th Percentile)

- **LCP (Largest Contentful Paint):** Good `≤ 2.5s` | Needs Improvement `> 2.5s–4.0s` | Poor `> 4.0s`
- **INP (Interaction to Next Paint):** Good `≤ 200ms` | Needs Improvement `> 200ms–500ms` | Poor `> 500ms`
- **CLS (Cumulative Layout Shift):** Good `≤ 0.10` | Needs Improvement `> 0.10–0.25` | Poor `> 0.25`
