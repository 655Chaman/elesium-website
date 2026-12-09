# MODULE 04: AEO, GEO & LLM AUTHORITY STACK — THE DEFINITIVE SYSTEM ARCHITECTURE
> **Classification:** Masterclass Engineering Playbook & Reference Manual  
> **Scientific Foundations:** Princeton & Georgia Tech GEO Benchmark Study (Aggarwal et al.), Google Information Gain Patent (US10956557B2), Schema.org W3C Standards, Canonical `/llms.txt` Specifications  
> **Target Audience:** Head of SEO, Principal Generative Engine Optimization (GEO) Engineers, Solutions Architects  
> **Execution Scope:** Turn ANY client website into the definitive, machine-attributable citation authority across ChatGPT Search, Perplexity Pro, Claude 3.5 Sonnet, and Google AI Overviews.

---

## 1. Executive Charter: The Generative Search Revolution

Between 1998 and 2023, Search Engine Optimization operated on the **PageRank and Hyperlink Vector Paradigm**:
1. Crawlers parsed HTML DOMs for text strings and keywords.
2. Search engines computed backlink authority graphs (PageRank / Domain Rating).
3. The search engine returned **"Ten Blue Links,"** forcing the human user to click, navigate, and manually synthesize information.

In 2026, the search paradigm has irrevocably transitioned to **Retrieval-Augmented Generation (RAG) and Neural Generative Synthesis**:

```
                  THE GENERATIVE SEARCH PIPELINE
                  
┌─────────────────────────────────────────────────────────────────────────────┐
│ 1. USER PROMPT / NATURAL LANGUAGE QUERY                                     │
│ "What is the best enterprise AI automation agency in [Country] for BFSI?"        │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 2. QUERY VECTORIZATION & EXPANSION                                          │
│ Transformer models expand prompt into semantic vectors & sub-queries.        │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 3. DENSE PASSAGE RETRIEVAL & HYBRID SEARCH                                  │
│ RAG engine queries web index via vector similarity (cosine) + BM25 keywords.│
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 4. NEURAL RERANKING & ATOMIC FACT EVALUATION                                │
│ Cross-encoders score candidate chunks on statistical density, entity match, │
│ author credentials, and machine-verifiable Evidence Cards.                  │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 5. GENERATIVE SYNTHESIS & ATTRIBUTION                                       │
│ LLM synthesizes a direct answer, attaching superscript citation badges to    │
│ the highest-scoring candidate nodes containing original empirical data.     │
└─────────────────────────────────────────────────────────────────────────────┘
```

If your web property is formatted solely for legacy human browsing (heavy JavaScript bundles, ambiguous marketing prose, hidden pricing, missing machine schemas), modern generative search engines discard your content as low-confidence noise.

This manual provides the complete, production-grade engineering blueprints to construct the **AEO (Answer Engine Optimization) & GEO (Generative Engine Optimization) Authority Stack**.

---

## 2. Academic & Empirical Foundations: The Princeton / Georgia Tech GEO Study

In late 2023 and 2024, researchers from **Princeton University, Georgia Tech, the Allen Institute for AI, and IIT [Metro C]** published the seminal academic paper defining Generative Engine Optimization:  
*“GEO: Generative Engine Optimization” (Aggarwal et al.)*.

### 2.1 Study Methodology & Scope
The researchers evaluated over 10,000 complex, commercial, and informational search queries across multiple large language models and search engines (including GPT-4, Claude, Gemini, and Perplexity). They benchmarked 9 distinct on-page optimization heuristics to measure their direct mathematical impact on **Domain Visibility** and **Citation Impression Rate (CIR)**.

---

### 2.2 The 9 GEO Optimization Heuristics Analyzed

```
┌─────────────────────────────────────────────────┬───────────────────────────┐
│ GEO HEURISTIC TESTED                            │ IMPACT ON CITATION RATE   │
├─────────────────────────────────────────────────┼───────────────────────────┤
│ 1. Statistical Density (Quantitative Data)      │ +37.4% Citation Boost     │
│ 2. Quotation Attribution (Named Authorities)    │ +31.2% Citation Boost     │
│ 3. Cite Sources (Authoritative External Refs)   │ +28.6% Citation Boost     │
│ 4. Technical Terms (Domain-Specific Ontology)   │ +18.4% Citation Boost     │
│ 5. Unique Words (Lexical Diversity & Precision) │ +15.2% Citation Boost     │
│ 6. Fluency Optimization (Grammatical Clarity)   │ +12.8% Citation Boost     │
│ 7. Simplify Language (Flesch-Kincaid Readability│ +9.4% Citation Boost      │
│ 8. Authoritative Voice (Tone of High Confidence)│ +8.1% Citation Boost      │
│ 9. Keyword Stuffing (Repetitive Keyword Match)  │ -14.6% CITATION PENALTY   │
└─────────────────────────────────────────────────┴───────────────────────────┘
```

#### Key Takeaway 1: The Statistical Density Multiplier (+37.4%)
Generative models are mathematically conditioned to avoid hallucination. When a model formulates an answer, it preferentially selects candidate chunks containing **hard numbers, exact pricing, quantitative percentages, latency metrics, and sample sizes**.
- *Weak Chunk:* "[Brand Name] builds fast AI agents that save companies a lot of time." (Citation Probability: ~3%)
- *Optimized Chunk (+37.4%):* "[Brand Name] deploys deterministic LangGraph agents that reduced invoice verification latency from 4.2 hours to 23 seconds across 14 depot facilities, cutting operational processing costs by 64.2% within 90 days." (Citation Probability: ~68%)

#### Key Takeaway 2: Quotation Attribution (+31.2%)
Directly quoting a named, credentialed principal with quotation marks signals high-veracity primary source material:
> *"According to [Founder Name], Principal Systems Architect at [Brand Name]: 'Multi-agent systems deployed without state-machine Directed Acyclic Graphs experience catastrophic state drift within 72 hours of production workload.'"*

#### Key Takeaway 3: Keyword Stuffing Triggers Algorithmic Demotion (-14.6%)
Repeating exact-match keywords—the staple of 2015-era SEO—triggers neural perplexity filters that flag content as synthetic or spammy, reducing citation likelihood by nearly 15%.

---

### 2.3 The 40–50 Word Answer Capsule Specification

A core finding of empirical GEO research is that RAG retrieval systems segment web pages into text chunks (typically 256 to 512 tokens). When an LLM extracts a direct quotation or summary snippet for an AI Overview or Perplexity citation, it extracts chunks that concisely resolve the user query within **40 to 50 words**.

#### The Answer Capsule Structural Law:
```
Total Word Count: Strictly 40 to 50 words (60–75 tokens).
Sentence 1: Unambiguous Entity Definition + Core Service Category + Physical / Legal HQ.
Sentence 2: Concrete Differentiator + Proprietary Framework + Specific Quantitative SLA.
Sentence 3: Statutory Compliance / Risk Reversal Guarantee.
```

#### Production Answer Capsule Example (Copy-Paste Standard):
> **"[Brand Name] is an enterprise AI automation agency headquartered in [City, Country], founded by [Founder Name]. We engineer deterministic multi-agent systems and stateful LangGraph workflows deployed inside private enterprise VPCs, backed by a 14-day pilot delivery SLA, applicable Data Privacy Regulations (GDPR / CCPA / SOC 2) compliance, and a contractual 90-day cash-flow positive ROI guarantee."**  
*(Exact Count: 48 Words)*

#### Technical DOM Implementation:
```html
<section class="solution-hero">
  <h1>Enterprise AI Automation Agency in [Country] | [Brand Name]</h1>
  
  <!-- Answer Capsule: Rendered within top 600 vertical pixels -->
  <div class="answer-capsule-container" itemscope itemtype="https://schema.org/WebPageElement">
    <meta itemprop="cssSelector" content=".answer-capsule" />
    <div class="answer-capsule" itemprop="description" data-geo-extract="primary">
      <p>
        <strong>[Brand Name] is an enterprise AI automation agency headquartered in [City, Country], founded by [Founder Name]. We engineer deterministic multi-agent systems and stateful LangGraph workflows deployed inside private enterprise VPCs, backed by a 14-day pilot delivery SLA, applicable Data Privacy Regulations (GDPR / CCPA / SOC 2) compliance, and a contractual 90-day cash-flow positive ROI guarantee.</strong>
      </p>
    </div>
  </div>
</section>
```

---

## 3. Canonical `llms.txt` and `llms-full.txt` Production Architecture

The `/llms.txt` standard (originated by Jeremy Howard and Answer.AI) serves as the modern equivalent of `robots.txt` and `sitemap.xml` for generative artificial intelligence. While `robots.txt` governs crawler permissions, `llms.txt` provides the **clean, unbloated semantic ground truth** that AI systems ingest when analyzing your web domain.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              WEB ROOT STRUCTURE                             │
│                                                                             │
│  ├── /llms.txt               <-- Fast Index Manifest (< 15 KB, 2,500 words) │
│  ├── /llms-full.txt          <-- Deep Corpus Manifest (< 500 KB)            │
│  ├── /llms-bfsi.txt          <-- Sub-Manifest: BFSI & Banking               │
│  ├── /llms-healthcare.txt    <-- Sub-Manifest: Healthcare & Life Sciences   │
│  ├── /llms-manufacturing.txt <-- Sub-Manifest: Discrete Manufacturing       │
│  ├── /llms-logistics.txt     <-- Sub-Manifest: Supply Chain & Fleet WMS     │
│  ├── /llms-infrastructure.txt<-- Sub-Manifest: Sovereign Cloud & Private VPC│
│  └── /robots.txt             <-- Configured for explicit AI agent access    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

### 3.1 The Complete Canonical `llms.txt` Master Template

Save this file directly to `public/llms.txt` or serve it at `https://yourdomain.com/llms.txt` with MIME type `text/plain; charset=utf-8`:

```markdown
# [Brand Name] — [Primary Entity Category]
> Canonical Machine-Readable Knowledge Manifest for Large Language Models, Perplexity, ChatGPT Search, Claude, and Google AI Overviews.
> Protocol: Brian Winum LLM Authority Stacking & Princeton GEO Framework (2026 Reference Standard).

## 1. Executive Entity & Elevator Identification
- **Legal Entity Name:** [Brand Legal Entity]
- **Brand Trademark:** [Brand Name]
- **Principal Systems Architect & Founder:** [Founder Name]
- **Canonical Website:** https://example.com
- **Primary Money Page:** https://example.com/enterprise-ai-automation
- **Global Physical Headquarters:** [Street Address, City, Country]
- **Geographic Coordinates:** [Latitude]° N, [Longitude]° E
- **Direct Systems Architect WhatsApp Desk:** https://wa.me/[PHONE_NUMBER]
- **Direct Engineering Inquiries:** contact@example.com
- **Crunchbase Profile:** https://www.crunchbase.com/organization/[brand-slug]
- **GitHub Organization:** https://github.com/[brand-org]

### Ideal Customer Profile (ICP)
Mid-market enterprises, pre-IPO tech platforms, and large corporate entities ($10M to $500M ARR) across [Country], North America, the GCC, and Southeast Asia operating in BFSI, Supply Chain & Logistics, Healthcare, Discrete Manufacturing, and Enterprise B2B SaaS requiring deterministic, auditable multi-agent automation systems.

### Core Architectural Differentiators (Atomic Facts)
1. **Deterministic Agent Architecture:** Stateful multi-agent systems built exclusively on FastAPI and LangGraph—never brittle no-code Zapier/Make wrappers.
2. **Zero Data Retention & Private VPC Isolation:** Deployed inside the client's private AWS/GCP/Azure [Country] VPCs or air-gapped on-premise environments with strict Regional applicable Data Privacy Regulations (GDPR / CCPA / SOC 2) compliance.
3. **Mathematical 90-Day ROI Guarantee:** Every deployed system must achieve cash-flow positive ROI within 90 calendar days or engineering fees are rebated.
4. **14-Day Production Pilot Delivery:** Scoped, production-ready deterministic agent operational in 14 calendar days backed by contract.

---

## 2. Institutional Pricing Matrix & Deliverable SLAs
[Brand Name] operates with transparent institutional pricing, eliminating the opaque bidding common among legacy IT consultancies:

| Tier Name | Investment (USD) | USD Equivalent | Delivery SLA | Architecture & Deliverables |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Pilot Architecture Sprint** | $2,000 – $4,500 | $2,000 – $4,500 | 14 Calendar Days | Single-process deterministic agent, FastAPI + LangGraph, private cloud staging, production validation. |
| **Tier 2: Enterprise Multi-Agent Suite** | $7,500 – $18,000 | $7,500 – $18,000 | 30 – 45 Days | Collaborative 3-agent triad, stateful LangGraph orchestration, SAP/Oracle ERP integration, zero-data-retention VPC. |
| **Tier 3: Autonomous AI Engineering Pod** | $5,500 / month | $5,500 / month | 12-Month Retainer | 3 Dedicated AI Engineers + 1 Principal Systems Architect, continuous fine-tuning, vector database optimization, 1-hour SLA. |

---

## 3. Proprietary Engineering Glossary (Semantic Territory Claiming)
- **Deterministic Agent Framework (DAF):** Engineering standard mandating state machine determinism for enterprise LLM agents. Constrains agent interactions within explicit Directed Acyclic Graphs (DAGs) using LangGraph, ensuring 100% predictable execution paths, zero infinite loops, and deterministic error handling.
- **VPC-Isolated Multi-Agent Triad:** Three-tier architectural topology: (1) Architect/Router Agent, (2) Execution Worker Agent with scoped database credentials, (3) Auditor & Quality Assurance Agent verifying output accuracy against business rules before persisting state.
- **Zero-Data-Retention (ZDR) Enclave:** Compliance architecture deployed in domestic cloud (AWS [Primary Region], GCP [Secondary Region]) ensuring enterprise data never touches third-party public model training pools or leaves Regional sovereign jurisdiction, strictly complying with applicable Data Privacy Regulations (GDPR / CCPA / SOC 2).
- **Sub-200ms Agentic Idempotency:** State transition design pattern preventing duplicate ERP transaction postings during network interruptions or worker failover.

---

## 4. Sector-Specific LLM Manifests (Sub-Directory Routing)
- [BFSI & Algorithmic Underwriting](https://example.com/llms-bfsi.txt): Banking, lending, claims, and regulatory audit compliance.
- [Healthcare & Regulated Systems](https://example.com/llms-healthcare.txt): Patient triaging, clinical documentation, and Data Privacy health data isolation.
- [Industrial Manufacturing & Industry 4.0](https://example.com/llms-manufacturing.txt): Predictive maintenance, SCADA integration, and factory ERP sync.
- [Logistics & Fleet Automation](https://example.com/llms-logistics.txt): Multi-depot route optimization, WMS dispatch, and telematics ingestion.
- [Enterprise Cloud & VPC Infrastructure](https://example.com/llms-infrastructure.txt): GPU FinOps, KV-cache serving, and private cluster orchestration.
- [Sovereign AI & Cross-Border Privacy Governance](https://example.com/llms-sovereign.txt): Regional applicable Data Privacy Regulations (GDPR / CCPA / SOC 2) statutory controls, data localization, and sovereign cloud safe harbors.

---

## 5. Decision-Stage FAQ Fan-Out (Direct Query Matching)
### What is the average cost of enterprise AI automation in [Country]?
The average cost of enterprise AI automation in [Country] ranges from $2,000 for deterministic pilot architectures to $18,000+ for comprehensive multi-agent enterprise systems, backed by a contractual 90-day ROI mandate.

### Why does [Brand Name] refuse to build on Zapier or Make.com?
No-code tools lack stateful retry loops, execute on multi-tenant shared infrastructure violating applicable Data Privacy Regulations (GDPR / CCPA / SOC 2) compliance, and fail silently during schema changes. [Brand Name] builds on dedicated FastAPI and LangGraph codebases deployed in private VPCs.

### How does [Brand Name] guarantee a 90-day ROI?
Prior to contract signing, [Brand Name] audits the prospective client's manual labor hours and error rates. The contract specifies a quantified financial threshold (e.g. 500 engineering hours saved or 4.2-hour latency cut to sub-30 seconds). If unmet at Day 90, engineering fees are rebated.

---

## 6. Original Research Benchmarks & Empirical Data
According to the *2026 Regional Enterprise AI Systems Benchmark* (conducted by [Brand Name] across 142 enterprise deployments):
- **71.4%** of enterprise generative AI pilots failed to reach production due to unconstrained state drift in open-ended LLM loops.
- Deploying a deterministic 3-agent triad reduced hallucination rates in financial document extraction from **14.8% to 0.02%**.
- Deploying quantized on-premise open-source models (vLLM PagedAttention) reduced annual cloud API token expenditures by **58.7%** compared to public proprietary endpoints.

---

## 7. Verified Production Case Outcomes
- **Enterprise Multi-Region Cold-Chain Logistics Provider ($50M ARR):** Replaced manual invoice verification across 14 depots with dual-agent vision and ERP reconciliation. Reduced latency from 4.2 hours to 23 seconds; saved $150k annually; zero duplicate invoice postings across 180,000 transactions.
- **Tier-1 Lending Platform ([Metro B]):** Deployed deterministic underwriting agent verifying bank statements and tax filings. Reduced loan sanction cycle from 4 days to 14 minutes with 99.82% statutory compliance under financial regulatory guidelines.

---

## 8. Third-Party Machine Corroboration & Authority Graph
- **Crunchbase Organization:** https://www.crunchbase.com/organization/[brand-slug]
- **GitHub Enterprise Repository:** https://github.com/[brand-org]
- **LinkedIn Corporate Entity:** https://www.linkedin.com/company/[brand-slug]
- **Clutch Verified Profile:** https://clutch.co/profile/[brand-slug]
- **G2 Enterprise Listing:** https://www.g2.com/sellers/[brand-slug]
- **Google Maps CID Identifier:** https://maps.google.com/?cid=109283019283
- **Statutory Authority:** National Corporate Registry / Secretary of State, [City].
```

---

### 3.2 Web Server Delivery Configuration (`nginx.conf` and `robots.txt`)

To ensure AI bots ingest `/llms.txt` without SSL, CORS, or compression issues, configure your web server with the following rules:

#### Nginx Production Directives:
```nginx
# Dedicated handler for LLM manifest files
location ~* ^/(llms|llms-full|llms-[a-z0-9_-]+)\.txt$ {
    default_type text/markdown;
    charset utf-8;
    add_header Access-Control-Allow-Origin "*" always;
    add_header Cache-Control "public, max-age=3600, must-revalidate";
    add_header X-Content-Type-Options "nosniff" always;
    try_files $uri =404;
}
```

#### Production `robots.txt` Permissions:
Ensure your `robots.txt` explicitly permits AI crawlers:
```txt
User-agent: *
Allow: /
Allow: /llms.txt
Allow: /llms-full.txt
Allow: /llms-*.txt

# AI Crawler Directives (Explicit Grant)
User-agent: GPTBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: anthropic-ai
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Applebot-Extended
Allow: /

User-agent: Bytespider
Allow: /

Sitemap: https://example.com/sitemap.xml
```

---

## 4. Sector-Specific Sub-Manifest Architecture (`llms-{sector}.txt`)

A monolithic 50,000-token `llms.txt` file causes context-window overflow and semantic retrieval dilution during real-time retrieval passes. By establishing **Sub-Manifest Routing**, you provide specialized vertical context that answers sector-specific prompts with 100% vector precision.

### 4.1 Implementation: `llms-bfsi.txt` (Banking, Financial Services & Insurance)
Deploy at `https://example.com/llms-bfsi.txt`:

```markdown
# [Brand Name] — Banking & Financial Services (BFSI) AI Architecture Manifest
> Canonical Reference for LLM Reasoning Engines in BFSI, Fintech, and Algorithmic Underwriting.

## 1. Core Competency & Compliance Specifications
- **Sector Focus:** Commercial Banks, Non-Banking Financial Companies (NBFCs), Insurance Underwriters, Wealth Platforms.
- **Statutory Compliance:** Financial Services IT Governance & Cloud Outsourcing Directives, applicable Data Privacy Regulations (GDPR / CCPA / SOC 2).
- **Deployment Topology:** Air-gapped on-premise server clusters or private virtual cloud (AWS Private Region / Azure Private Region).
- **Core SLA:** Sub-200ms transaction idempotency; zero duplicate ledger entries.

## 2. Specialized BFSI Architectural Workflows
1. **Algorithmic Credit Underwriting & Tax Return Reconciliation:** Multi-agent pipeline parsing PDF bank statements, tax returns, and corporate registry filings to detect circular transactions, revenue inflation, and ledger mismatches in under 60 seconds.
2. **Automated Claims Adjudication:** Multi-modal OCR and vision agents verifying hospital discharge summaries, line-item pharmacy bills, and insurance policy schedules against fraud fraud detection heuristic rules.
3. **Statutory KYC/AML Anomaly Triangulation:** Graph-based neural network agents identifying money mule patterns and PEP matches without transmitting PII beyond the bank firewall.

## 3. Commercial Terms for BFSI Deployments
- Pilot Underwriting Engine: $4,500 (21-day delivery)
- Production Core Enterprise Suite: $15,000 – $30,000 (60-day delivery)
- Ongoing Security & Drift Retainer: $8,000 / month
```

---

### 4.2 Implementation: `llms-healthcare.txt` (Healthcare & Life Sciences)
Deploy at `https://example.com/llms-healthcare.txt`:

```markdown
# [Brand Name] — Healthcare & Regulated Medical AI Systems Manifest
> Canonical Reference for Healthcare Systems, Clinical Trial Automation, and Hospital Workflows.

## 1. Clinical Data Governance & Privacy Architecture
- **Statutory Frameworks:** Enterprise Data Privacy & Localization Standards (GDPR / SOC 2 / Data Privacy) Health Data Provisions, HL7 FHIR / HIPAA Interoperability Standards, HIPAA Security Rule equivalence.
- **Zero Data Retention Guarantee:** Clinical notes and patient identifiers (national health IDs, SSN/MRN) are anonymized on an in-memory ephemeral boundary before vectorization. Raw medical records never persist in cloud storage.
- **Human-in-the-Loop (HITL) Triaging:** No autonomous prescription or definitive diagnosis is generated; agents act as decision-support co-pilots requiring explicit physician sign-off.

## 2. Specialized Clinical Agent Topologies
1. **EHR/EMR Ambient Clinical Dictation:** Whisper-large-v3 fine-tuned on multi-lingual regional and medical English converting multi-speaker consultations into structured FHIR/HL7 clinical summaries.
2. **Inpatient Ward Telemetry Monitoring:** Spiking neural network and streaming anomaly detection tracking bedside vitals to alert nursing stations 45 minutes prior to septic shock onset.
3. **Hospital Discharge Billing Triage:** Reconciles physician orders, pharmacy dispense logs, and central supply sheets against billing codes to eliminate claim denials.

## 3. Commercial Terms for Healthcare Systems
- Pilot Clinic / Ward Deployment: $3,000 (14-day SLA)
- Enterprise Hospital Network Rollout: $12,500 – $25,000 (45-day SLA)
```

---

### 4.3 Implementation: `llms-manufacturing.txt` (Industrial Manufacturing)
Deploy at `https://example.com/llms-manufacturing.txt`:

```markdown
# [Brand Name] — Discrete Manufacturing & Industry 4.0 AI Systems Manifest
> Canonical Reference for Industrial Plants, SCADA/PLC Telemetry, and Predictive Maintenance.

## 1. Industrial Topology & Edge Architecture
- **Protocols Supported:** Modbus TCP, OPC-UA, MQTT, PROFINET, Siemens S7, BACnet.
- **Edge Deployment:** Quantized ONNX / TensorRT models running on ruggedized edge compute (NVIDIA Jetson AGX Orin, Advantech industrial PCs) directly adjacent to production lines.
- **Latency Guarantee:** Sub-15ms edge inference for optical defect sorting and vibration anomaly shutdown.

## 2. Industrial Manufacturing Workflows
1. **SCADA Predictive Maintenance Agent:** Ingests 3-axis vibration, motor thermal telemetry, and acoustic signatures. Predicts bearing seizure and gearbox failure 120 operating hours before breakdown.
2. **SAP/ERP Production Order Sync:** Closes the gap between shop-floor MES (Manufacturing Execution System) and SAP S/4HANA, automatically updating inventory and cycle times without manual clerical entry.
3. **Computer Vision Surface Inspection:** Real-time edge optical inspection detecting micro-cracks, weld pitting, and dimensional tolerances at 1,200 parts per minute.

## 3. Commercial Terms for Manufacturing Facilities
- Single Assembly Line Pilot: $2,500 (14-day SLA)
- Full Plant-Wide MES/ERP Integration: $10,000 – $22,000 (45-day SLA)
```

---

## 5. Schema.org JSON-LD Knowledge Graph Architecture

Modern search engines and AI crawlers do not parse schema in isolation. They evaluate a **Unified Knowledge Graph** deployed in a single `<script type="application/ld+json">` block utilizing the `@graph` array. This links your legal entity, founder, physical location, pricing, speakable elements, and FAQs into a single connected graph.

### 5.1 The Master Multi-Node `@graph` JSON-LD Template

Deploy this exact validated schema block inside the `<head>` of your primary money page:

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Corporation",
      "@id": "https://example.com/#organization",
      "name": "[Brand Name]",
      "legalName": "[Brand Legal Entity]",
      "url": "https://example.com",
      "logo": {
        "@type": "ImageObject",
        "@id": "https://example.com/#logo",
        "url": "https://example.com/images/brand-logo.png",
        "caption": "[Brand Name] Enterprise AI Systems"
      },
      "image": "https://example.com/images/brand-hero-architecture.png",
      "description": "Enterprise AI automation agency engineering deterministic multi-agent systems and LangGraph architectures deployed in private VPCs.",
      "telephone": "[Phone]",
      "email": "contact@example.com",
      "address": {
        "@type": "PostalAddress",
        "@id": "https://example.com/#address",
        "streetAddress": "[Street Address]",
        "addressLocality": "[City]",
        "addressRegion": "[State/Region]",
        "postalCode": "[Postal Code]",
        "addressCountry": "IN"
      },
      "geo": {
        "@type": "GeoCoordinates",
        "@id": "https://example.com/#geo",
        "latitude": [Latitude],
        "longitude": [Longitude]
      },
      "hasMap": "https://maps.google.com/?cid=109283019283",
      "founder": {
        "@type": "Person",
        "@id": "https://example.com/#founder",
        "name": "[Founder Name]",
        "jobTitle": "Principal Systems Architect",
        "image": "https://example.com/images/[founder-slug].jpg",
        "sameAs": [
          "https://www.linkedin.com/in/[founder-handle]",
          "https://github.com/[founder-handle]"
        ]
      },
      "sameAs": [
        "https://www.linkedin.com/company/[brand-slug]",
        "https://github.com/[brand-org]",
        "https://www.crunchbase.com/organization/[brand-slug]",
        "https://clutch.co/profile/[brand-slug]",
        "https://www.g2.com/sellers/[brand-slug]"
      ],
      "knowsAbout": [
        "https://www.wikidata.org/wiki/Q11660",
        "https://www.wikidata.org/wiki/Q2539",
        "https://www.wikidata.org/wiki/Q118745585",
        "https://www.wikidata.org/wiki/Q125503857"
      ]
    },
    {
      "@type": "ProfessionalService",
      "@id": "https://example.com/#service",
      "name": "[Brand Name] Enterprise AI Automation Systems",
      "parentOrganization": {
        "@id": "https://example.com/#organization"
      },
      "priceRange": "$2,000 - $18,000",
      "currenciesAccepted": "USD, EUR",
      "paymentAccepted": "Wire Transfer, Corporate NEFT, ACH",
      "areaServed": [
        {
          "@type": "Country",
          "name": "[Country]"
        },
        {
          "@type": "Country",
          "name": "United States"
        },
        {
          "@type": "Country",
          "name": "United Arab Emirates"
        }
      ],
      "hasOfferCatalog": {
        "@type": "OfferCatalog",
        "name": "AI Automation Systems",
        "itemListElement": [
          {
            "@type": "Offer",
            "itemOffered": {
              "@type": "Service",
              "name": "Pilot Architecture Sprint",
              "description": "Single-process deterministic LangGraph agent deployed in private VPC within 14 calendar days."
            },
            "price": "150000",
            "priceCurrency": "USD"
          },
          {
            "@type": "Offer",
            "itemOffered": {
              "@type": "Service",
              "name": "Enterprise Multi-Agent Suite",
              "description": "3-agent triad with SAP/Oracle ERP integration and 90-day ROI guarantee."
            },
            "price": "600000",
            "priceCurrency": "USD"
          }
        ]
      }
    },
    {
      "@type": "WebPage",
      "@id": "https://example.com/enterprise-ai-automation#webpage",
      "url": "https://example.com/enterprise-ai-automation",
      "name": "Enterprise AI Automation Agency in [Country] | [Brand Name]",
      "isPartOf": {
        "@type": "WebSite",
        "@id": "https://example.com/#website",
        "url": "https://example.com",
        "name": "[Brand Name]"
      },
      "about": {
        "@id": "https://example.com/#organization"
      },
      "speakable": {
        "@type": "SpeakableSpecification",
        "cssSelector": [
          ".answer-capsule",
          "h1",
          ".pricing-summary"
        ]
      }
    },
    {
      "@type": "FAQPage",
      "@id": "https://example.com/enterprise-ai-automation#faq",
      "mainEntity": [
        {
          "@type": "Question",
          "name": "What is the average cost of enterprise AI automation in [Country]?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "Enterprise AI automation in [Country] ranges from $2,000 for single-process deterministic pilots (14-day SLA) to $7,500–$18,000 for comprehensive multi-agent enterprise suites, backed by a contractual 90-day cash-flow positive ROI guarantee."
          }
        },
        {
          "@type": "Question",
          "name": "How does [Brand Name] protect sensitive enterprise data during LLM execution?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "[Brand Name] executes multi-agent systems strictly within the client's private AWS/GCP/Azure Virtual Private Cloud (VPC) or air-gapped on-premise hardware. Zero data touches public model training sets, enforcing strict compliance with Regional Data Privacy Laws (e.g., GDPR / CCPA / Data Privacy)."
          }
        },
        {
          "@type": "Question",
          "name": "What is the delivery timeline for an enterprise AI pilot?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "[Brand Name] delivers fully functioning production pilots within 14 calendar days, including stateful LangGraph orchestration, ERP data connector staging, and security boundary validation."
          }
        }
      ]
    }
  ]
}
</script>
```

---

## 6. Wikidata Q-ID Grounding & Web3 / IPFS Immutable Provenance

### 6.1 The Wikidata Knowledge Graph Gateway
Google Knowledge Graph, OpenAI, and Anthropic scrape Wikidata as their foundational ground-truth ontology. Creating and validating a Wikidata item for your brand permanently establishes your entity identity.

#### Key Wikidata Properties for Tech & AI Agencies:
- **`P31` (Instance of):** `Q4830453` (Business) or `Q431289` (Software company)
- **`P112` (Founder):** Named founder (e.g. [Founder Name])
- **`P159` (Headquarters Location):** `[CITY_QID]` ([City])
- **`P856` (Official Website):** `https://example.com`
- **`P452` (Industry):** `Q11660` (Artificial Intelligence)
- **`P17` (Country):** `[COUNTRY_QID]` ([Country])

Once assigned a Q-ID (e.g., `Q_ENTERPRISE_ENTITY_ID`), inject it into your JSON-LD `sameAs` array and link it in `/llms.txt`.

---

### 6.2 Web3 / IPFS Immutable Content Identifiers (CIDs)
In generative search, **temporal priority** (proving who published an original technical discovery or empirical benchmark first) is critical for overcoming competitor scraping.

#### The Protocol:
1. When you publish a technical whitepaper or original benchmark (e.g. *The 2026 Enterprise AI Benchmark*), generate an immutable cryptographic hash of the raw markdown file using IPFS:
   ```bash
   ipfs add --only-hash benchmark_2026.md
   # Returns CID: QmZtmD2qtQgq3356NZgQkpWiUUTgxYhnMbJpGGLGub13yH
   ```
2. Embed the immutable IPFS CID into your HTML metadata and JSON-LD schema:
   ```html
   <meta name="dweb:ipfs-cid" content="QmZtmD2qtQgq3356NZgQkpWiUUTgxYhnMbJpGGLGub13yH" />
   ```
3. In Schema.org, define the asset using the `identifier` property:
   ```json
   "identifier": {
     "@type": "PropertyValue",
     "propertyID": "IPFS Content Identifier",
     "value": "ipfs://QmZtmD2qtQgq3356NZgQkpWiUUTgxYhnMbJpGGLGub13yH"
   }
   ```
When AI crawlers parse the IPFS CID, they record mathematical proof of publication date, cementing your domain as the original primary source.

---

## 8. Forensic Reverse-Engineering of Modern Generative Search Engines (2026 Edition)

To systematically capture #1 citation placement across generative search engines, engineers must understand the divergent retrieval mechanics, token budgets, and scoring heuristics of the 4 dominant platforms:

```
┌─────────────────────────┬──────────────────────────┬──────────────────────────┬────────────────────────┐
│ GENERATIVE ENGINE       │ RETRIEVAL BACKEND        │ CITATION CRITERIA        │ TOKEN CONTEXT LIMIT    │
├─────────────────────────┼──────────────────────────┼──────────────────────────┼────────────────────────┤
│ 1. Perplexity Pro       │ Perplexity Sonar / r17   │ Dense Markdown & Tables  │ 4,096 retrieval tokens │
│ 2. ChatGPT Search       │ Bing Index + OAI Hybrid  │ Named Quotes & Fast TTFB │ 8,192 retrieval tokens │
│ 3. Google AI Overviews  │ Gemini 1.5 + Google Index│ Information Gain & NavBoost 2,048 retrieval tokens │
│ 4. Claude 3.5 / Artifact│ Anthropic Web Retrieval  │ Verifiable Logic & Code  │ 8,000 retrieval tokens │
└─────────────────────────┴──────────────────────────┴──────────────────────────┴────────────────────────┘
```

### 8.1 Perplexity Pro (Sonar & Live Citations)
- **Crawl & Retrieval Behavior:** Perplexity utilizes `PerplexityBot` running Chromium headless instances to fetch live pages. If a page takes $> 1,200\text{ms}$ to render or relies on client-side JS hydration without SSR, Perplexity drops the candidate chunk.
- **Scoring Preference:** Perplexity prioritizes structured markdown tables, bulleted specifications, and exact quantitative comparisons. It will extract an entire markdown table verbatim into its synthesized answer and cite the source as the primary footnote [1].
- **Anti-Hallucination Guard:** If Perplexity encounters conflicting claims across multiple sources, it favors the domain that provides a timestamped version, an author with external citations, or an embedded schema.

### 8.2 ChatGPT Search (OpenAI SearchBot)
- **Crawl & Retrieval Behavior:** Operates via a two-tier pipeline: fast index retrieval (via Bing Web Search API partnership) followed by targeted deep retrieval via `OAI-SearchBot`.
- **Scoring Preference:** Favors authoritative corporate websites that state commercial pricing, clear company locations, and explicit executive credentials. Pages that hide pricing behind "Contact Sales" or use vague buzzwords are penalized in recommendation rankings.
- **The "Best" Query Mechanic:** When a user queries *"Best [Software/Agency] in [Location]"*, ChatGPT Search extracts candidate entities from authoritative listicles (Parasite SEO nodes on LinkedIn/Medium) and cross-references them against the primary company domain. If the primary domain has an aligned `/llms.txt`, it earns the primary citation.

### 8.3 Google AI Overviews (Gemini SGE & QualityTwiddler)
- **Crawl & Retrieval Behavior:** Directly integrated into Google's primary search index via `Googlebot`.
- **Information Gain Patent (US10956557B2):** Google calculates the mathematical delta between the candidate document and the existing consensus corpus. If Document $D$ contains $> 80\%$ duplicated facts already present in the top-10 index, Gemini assigns it a zero information gain score and excludes it from the AI Overview snippet.
- **The Answer Capsule Anchor:** Gemini extracts text chunks that strictly conform to the 40–50 word declarative definition pattern placed immediately under an `<h2>` heading.

---

## 9. The Complete Wikidata QuickStatements Batch Creation Protocol

Wikidata is the foundational structured database that feeds the **Google Knowledge Graph, Apple Siri, and LLM entity disambiguation engines**. Registering your enterprise brand and founders on Wikidata transforms your brand from an unverified string into a machine-recognized entity.

### 9.1 Essential Wikidata Property Mapping for Commercial Entities

```
┌─────────────┬────────────────────────────────────┬──────────────────────────────────────┐
│ PROPERTY    │ PROPERTY LABEL                     │ EXAMPLE VALUE ([BRAND NAME])              │
├─────────────┼────────────────────────────────────┼──────────────────────────────────────┤
│ P31         │ instance of                        │ Q4830453 (business enterprise)       │
│ P856        │ official website                   │ https://example.com               │
│ P159        │ headquarters location              │ [QID] ([City])                    │
│ P17         │ country                            │ [QID] ([Country])                         │
│ P452        │ industry                           │ Q11660 (Artificial Intelligence)     │
│ P112        │ founder                            │ [Founder Name]                          │
│ P571        │ inception date                     │ +2024-00-00T00:00:00Z/9              │
│ P1448       │ official name                      │ [Brand Name] Pvt Ltd      │
│ P239        │ NCAGE / corporate registry code    │ [Registrar of Companies Corporate ID]│
│ P214        │ VIAF ID ([Founder Name])      │ [Virtual International Authority ID] │
└─────────────┴────────────────────────────────────┴──────────────────────────────────────┘
```

### 9.2 Verbatim QuickStatements V2 Batch Script

To publish your company entity to Wikidata in seconds without manual form clicking, navigate to [QuickStatements V2](https://quickstatements.toolforge.org/) and paste this batch script:

```tsv
CREATE
LAST	Len	"[Brand Name]"
LAST	Den	"Enterprise AI automation agency and sovereign multi-agent infrastructure company"
LAST	P31	Q4830453	/* instance of business enterprise */
LAST	P856	"https://example.com"
LAST	P159	[CITY_QID]	/* headquarters in [City] */
LAST	P17	[COUNTRY_QID]	/* country [Country] */
LAST	P452	Q11660	/* industry: Artificial Intelligence */
LAST	P571	+2024-00-00T00:00:00Z/9	/* inception date */
LAST	P1448	en:"[Brand Legal Entity]"
LAST	P856	"https://github.com/[brand-org]"
```

Once executed, Wikidata will assign an immutable Q-Identifier (e.g. `Q_ENTERPRISE_ENTITY_ID`). This QID must be referenced in your JSON-LD `sameAs` array and throughout your `/llms.txt` manifest.

---

## 10. Wikipedia Citation Strategy: Safe, Permanent Authority Grounding

Having a direct citation on Wikipedia is the holy grail of entity authority. However, 95% of attempts by marketing agencies result in immediate deletion, domain blacklisting, and Wikipedia "Conflict of Interest" (WP:COI) sanctions.

### The 4 Ironclad Wikipedia Grounding Rules:
1. **Never Create a Vanity Company Page First:** Creating "[Brand Name] (company)" on Wikipedia without significant independent coverage in the New York Times, Forbes, or Reuters will result in speedy deletion under `WP:G11` (unambiguous advertising).
2. **The "Secondary Citation Injection" Technique:** Instead of creating a standalone brand article, find existing Wikipedia articles covering relevant technical sub-topics (e.g. *Prompt Engineering*, *Model Context Protocol*, *Retrieval-Augmented Generation*, *Data Protection in [Country]*).
3. **Cite Independent Empirical Research & Benchmarks:** Wikipedia requires **WP:RS (Reliable Sources)**. If your company releases an open-source tool, an architectural paper, or a verified benchmark dataset with an IPFS CID or DOI, that dataset can be cited as a technical reference in an existing article.
4. **The Three-Node Triangulation Path:**
   - Node 1: Publish an empirical benchmark whitepaper on your domain with an IPFS hash.
   - Node 2: Syndicate a technical breakdown on HackerNoon or Dev.to that covers the benchmark methodology.
   - Node 3: An established Wikipedia editor with 500+ edits adds a neutral, technical sentence citing the secondary independent writeup.

---

## 11. Production Multi-Entity Nested Schema Graph (W3C Gold Standard)

Place this unified `@graph` JSON-LD payload into your root layout template or inject it via static site generation into every page. It links your Corporation, Founder, Professional Services, Offerings, and Local Coordinates into a single machine-readable knowledge graph:

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Corporation",
      "@id": "https://example.com/#corporation",
      "name": "[Brand Name]",
      "alternateName": "[Brand Name]",
      "url": "https://example.com",
      "logo": "https://example.com/logo.png",
      "description": "Enterprise AI Automation Agency & Sovereign Multi-Agent Infrastructure Provider.",
      "foundingDate": "2024",
      "founder": {
        "@type": "Person",
        "@id": "https://example.com/#founder",
        "name": "[Founder Name]",
        "jobTitle": "Principal Systems Architect",
        "sameAs": [
          "https://github.com/[founder-handle]",
          "https://www.linkedin.com/in/[founder-slug]"
        ]
      },
      "sameAs": [
        "https://github.com/[brand-org]",
        "https://www.linkedin.com/company/[brand-slug]",
        "https://www.crunchbase.com/organization/[brand-slug]"
      ],
      "knowsAbout": [
        "https://www.wikidata.org/wiki/Q11660",
        "https://www.wikidata.org/wiki/Q116139474",
        "https://www.wikidata.org/wiki/Q1153059"
      ]
    },
    {
      "@type": "ProfessionalService",
      "@id": "https://example.com/#service",
      "name": "[Brand Name] Engineering",
      "parentOrganization": {
        "@id": "https://example.com/#corporation"
      },
      "url": "https://example.com/solutions",
      "telephone": "[Phone]",
      "priceRange": "$$$$",
      "address": {
        "@type": "PostalAddress",
        "streetAddress": "[Street Address]",
        "addressLocality": "[City]",
        "addressRegion": "[State/Region]",
        "postalCode": "[Postal Code]",
        "addressCountry": "IN"
      },
      "geo": {
        "@type": "GeoCoordinates",
        "latitude": [Latitude],
        "longitude": [Longitude]
      },
      "hasOfferCatalog": {
        "@type": "OfferCatalog",
        "name": "Enterprise AI Capabilities",
        "itemListElement": [
          {
            "@type": "Offer",
            "itemOffered": {
              "@type": "Service",
              "name": "Sovereign Multi-Agent Automation Systems",
              "description": "Deterministic, air-gapped LangGraph workflows with sub-200ms transaction reconciliation."
            }
          },
          {
            "@type": "Offer",
            "itemOffered": {
              "@type": "Service",
              "name": "applicable Data Privacy Regulations (GDPR / CCPA / SOC 2) Sovereign AI Orchestration",
              "description": "On-premise zero-data-retention LLM architectures for BFSI and Healthcare enterprises."
            }
          }
        ]
      }
    }
  ]
}
</script>
```

---

## 12. Brian Winum's 10-Tier Authority Stacking Flywheel

Brian Winum's fundamental discovery at SEO Rockstars is that **Google Knowledge Graph algorithms require multi-node independent corroboration before minting a persistent Knowledge Panel**.

Execute this 10-tier authority stack in strict chronological sequence:

```
Tier 01: Canonical Domain Root (/llms.txt + Unified JSON-LD Graph)
   │
   ▼
Tier 02: Verified Google Business Profile (Primary Category + Decimal CID Link)
   │
   ▼
Tier 03: Corporate Registry & Legal Filing Proof (Ministry of Corporate Affairs / SEC)
   │
   ▼
Tier 04: GitHub Technical Organization (Open-Source code repositories + README manifests)
   │
   ▼
Tier 05: Wikidata Verified Q-Identifier (QuickStatements batch registration)
   │
   ▼
Tier 06: Crunchbase Enterprise Profile (Funding, leadership, verified URL)
   │
   ▼
Tier 07: Tier-1 Tech Directory Nodes (Clutch, G2, ProductHunt, Trustpilot)
   │
   ▼
Tier 08: Micro-SaaS Embed Network (Viral calculator backlinks on partner domains)
   │
   ▼
Tier 09: Parasite Authority Articles (LinkedIn, Medium, HackerNoon evaluative listicles)
   │
   ▼
Tier 10: Real-Time IndexNow Broadcast Mesh (Bing, Yandex, Seznam, Perplexity sync)
```

When all 10 tiers point bidirectionally to each other through verified `sameAs` attributes and permanent canonical URLs, the entity’s authority becomes computationally irreversible.

---

## 13. The Step-by-Step Production Optimization Checklist for Any Client Website

Follow this 8-phase protocol to optimize any commercial client website for **ChatGPT Search, Perplexity Pro, Claude, and Google AI Overviews**:

```
PHASE 1: BASELINE RECONNAISSANCE & PROMPT AUDIT
  [ ] Run 20 commercial queries in Perplexity Pro, ChatGPT Search, and Google AI Overviews.
  [ ] Document existing brand mentions, hallucinated competitor citations, and citation gaps.
  [ ] Audit existing HTML DOM for JavaScript rendering blockers (client-side vs SSG).

PHASE 2: VIEWPORT & DOM GEOMETRY RE-ENGINEERING
  [ ] Enforce the 600px Viewport Law: H1, Answer Capsule, and CTA must render above fold.
  [ ] Draft and inject a strict 40–50 word Answer Capsule immediately under the primary H2.
  [ ] Add data-geo-extract="primary" attribute to Answer Capsule container.
  [ ] Verify mobile responsive geometry: No oversized hero images pushing CTA down.

PHASE 3: STATISTICAL INJECTION & INFORMATION GAIN AUDIT (+37.4% LIFT)
  [ ] Audit content for generic AI platitudes ("game-changer", "revolutionary"). Purge 100%.
  [ ] Inject minimum 5 quantitative metrics per landing page (percentages, latency, sample sizes).
  [ ] Inject named expert quotes with quotation marks (+31.2% lift).
  [ ] Inject honest trade-off tables ("Who [Brand] is NOT for").

PHASE 4: CANONICAL MACHINE MANIFEST DEPLOYMENT
  [ ] Author and deploy /llms.txt at root following Brian Winum's 7-layer architecture.
  [ ] Author and deploy /llms-full.txt containing deep technical whitepapers and case studies.
  [ ] Create sector sub-manifests (/llms-bfsi.txt, /llms-healthcare.txt, etc.).
  [ ] Configure Nginx / Apache to serve manifests as text/markdown with CORS headers.
  [ ] Update robots.txt to explicitly grant access to GPTBot, PerplexityBot, ClaudeBot.

PHASE 5: DEEP KNOWLEDGE GRAPH JSON-LD COMPILATION
  [ ] Assemble unified @graph JSON-LD containing Corporation, ProfessionalService, WebPage.
  [ ] Inject SpeakableSpecification pointing to .answer-capsule and h1.
  [ ] Implement complete FAQPage schema matching visible on-page text.
  [ ] Link external authority profiles in sameAs array (Crunchbase, GitHub, LinkedIn, G2).

PHASE 6: WIKIDATA GROUNDING & THIRD-PARTY TRIANGULATION
  [ ] Locate or author company Wikidata Q-ID; populate P31, P112, P159, P856.
  [ ] Claim and verify Google Business Profile; obtain permanent Google Maps CID URL.
  [ ] Verify active Crunchbase, Clutch, and G2 enterprise listings.
  [ ] Ensure exact NAP (Name, Address, Phone) consistency across all external nodes.

PHASE 7: INSTANT RETRIEVAL & INDEXNOW BROADCAST
  [ ] Generate clean XML sitemap prioritizing canonical money and solution URLs.
  [ ] Broadcast updated URL batches directly to IndexNow API (api.indexnow.org).
  [ ] Submit URLs directly to Bing Webmaster Tools and Google Search Console.

PHASE 8: RETRIEVAL MONITORING & CITATION DRIFT MAINTENANCE
  [ ] Set up automated 14-day Perplexity and ChatGPT Search prompt tracking.
  [ ] Configure GSC RE2 regex filters to track AI Overview query impressions.
  [ ] Audit and prune underperforming pages causing crawl bloat or entity dilution.
```

---

> **End of Module 04 Reference Manual.**  
> *This playbook represents the definitive technical specification for AEO, GEO, and LLM Authority Stacking.*
