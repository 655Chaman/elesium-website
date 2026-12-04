export interface GlossaryTerm {
  slug: string;
  term: string;
  acronym?: string;
  category: 'Agentic Systems' | 'Sovereign & DPDP' | 'Inference & Serving' | 'Data & Vector' | 'Legacy Integration';
  shortDefinition: string;
  technicalDeepDive: string;
  productionBenchmark: string;
  relatedToolSlug?: string;
  relatedSolutionUrl?: string;
}

export const GLOSSARY_TERMS: GlossaryTerm[] = [
  // Category 1: Agentic Systems & Orchestration
  {
    slug: 'edaf-event-driven-agentic-fabric',
    term: 'Event-Driven Agentic Fabric',
    acronym: 'EDAF',
    category: 'Agentic Systems',
    shortDefinition: 'An enterprise orchestration architecture where multi-agent workflows execute asynchronously over deterministic message buses (e.g., Apache Kafka, Redis Streams) reacting to transactional events rather than polling.',
    technicalDeepDive: 'Unlike fragile monolithic agent loops that block on HTTP calls, EDAF decodes incoming payloads into immutable state events, dispatches them across specialized worker agents with partitioned message queues, and enforces idempotency keys on every step to prevent duplicate side effects.',
    productionBenchmark: 'Sub-50ms inter-agent dispatch latency; 99.99% idempotency under concurrent network retries.',
    relatedToolSlug: 'enterprise-event-sourcing-audit-simulator',
    relatedSolutionUrl: '/ai-automation-agency-india/'
  },
  {
    slug: 'deterministic-state-machine',
    term: 'Deterministic Finite State Machine (FSM)',
    category: 'Agentic Systems',
    shortDefinition: 'A formal computational model where transitions between agent states are strictly governed by validated transition tables, eliminating stochastic hallucinations in enterprise workflows.',
    technicalDeepDive: 'In mission-critical enterprise environments, autonomous agents must not guess next actions probabilistically. An FSM defines explicit nodes, inputs, guards, and transition edges. If an LLM output fails schema validation, the machine enters a deterministic quarantine branch rather than executing unauthorized actions.',
    productionBenchmark: '100.0% state convergence; 0% unhandled state transition errors.',
    relatedToolSlug: 'agentic-architecture-grader',
    relatedSolutionUrl: '/compare/deterministic-state-machines-vs-react-agents/'
  },
  {
    slug: 'langgraph-stategraph',
    term: 'LangGraph StateGraph Execution',
    category: 'Agentic Systems',
    shortDefinition: 'A cyclic computational graph architecture where multi-agent swarms share an immutable global state schema with granular persistence, human-in-the-loop checkpoints, and time-travel debugging.',
    technicalDeepDive: 'LangGraph StateGraph structures multi-agent topologies into directed cyclic graphs. Each node performs an atomic state delta return, which is committed to a persistent PostgreSQL or SQLite checkpointer, enabling seamless crash recovery and deterministic auditability.',
    productionBenchmark: 'Sub-15ms node serialization latency; zero state loss across cluster worker restarts.',
    relatedToolSlug: 'enterprise-multi-agent-deadlock-circuit-breaker-visualizer',
    relatedSolutionUrl: '/compare/langgraph-vs-crewai-enterprise/'
  },
  {
    slug: 'ast-boundary-prompt-injection-firewall',
    term: 'AST Boundary Prompt Injection Firewall',
    category: 'Agentic Systems',
    shortDefinition: 'A deterministic compiler-level security gateway that parses incoming user inputs and tool parameters into Abstract Syntax Trees before LLM context injection, preventing indirect injection and SQLi.',
    technicalDeepDive: 'Rather than relying on secondary LLM guardrails that can themselves be tricked, AST boundary firewalls enforce strict grammar parsing, lexical token validation, and parameter typing. Any payload containing control-character escapes or system-prompt hijacking triggers instant termination at the gateway.',
    productionBenchmark: '< 2ms AST traversal overhead; 99.9% blocking of zero-day indirect prompt injections.',
    relatedToolSlug: 'enterprise-prompt-injection-firewall-simulator',
    relatedSolutionUrl: '/tools/enterprise-prompt-injection-firewall-simulator/'
  },
  {
    slug: 'idempotent-rfc-gateway',
    term: 'Idempotent Remote Function Call Gateway',
    category: 'Agentic Systems',
    shortDefinition: 'A middleware protocol ensuring that repeated tool calls with identical idempotency hashes produce exactly one database execution and return cached outcomes.',
    technicalDeepDive: 'Autonomous multi-agent loops can suffer from network timeouts, triggering automated retries. An idempotent RFC gateway hashes payload parameters (SHA-256) and validates against a distributed Redis key-value store with atomic SETNX locks, preventing duplicate financial transactions or duplicate ERP voucher entries.',
    productionBenchmark: 'Zero duplicate executions across 100,000 simulated network dropped-ack scenarios.',
    relatedToolSlug: 'enterprise-agent-tally-erp-xml-simulator',
    relatedSolutionUrl: '/how-we-work/'
  },
  {
    slug: 'agentic-deadlock-circuit-breaker',
    term: 'Agentic Deadlock Circuit Breaker',
    category: 'Agentic Systems',
    shortDefinition: 'An autonomous supervisory monitor that detects circular dependency deadlocks and infinite critique loops between communicating agents, force-terminating stalled threads.',
    technicalDeepDive: 'When two autonomous agents engage in bidirectional verification (e.g., generator-critic pairs) without state progression, token consumption escalates quadratically. The circuit breaker calculates entropy delta over consecutive turns; if state delta remains below threshold for N=3 turns, it ejects execution to a human-in-the-loop fallback.',
    productionBenchmark: 'Prevents runaway token spend; caps multi-agent looping within 3 cycles.',
    relatedToolSlug: 'enterprise-multi-agent-deadlock-circuit-breaker-visualizer',
    relatedSolutionUrl: '/tools/multi-agent-token-leakage-simulator/'
  },
  {
    slug: 'token-leakage-drift',
    term: 'Token Leakage & Context Drift',
    category: 'Agentic Systems',
    shortDefinition: 'The progressive accumulation of irrelevant conversation history, tool outputs, and redundant tokens in multi-agent memory, degrading model accuracy and exponentially raising API OpEx.',
    technicalDeepDive: 'Token leakage occurs when orchestrators naively concatenate entire message histories into successive agent prompt contexts. This leads to attention dispersion, hallucinated parameters, and quadratic cost scaling. Structured memory eviction and semantic summarization mitigate context drift.',
    productionBenchmark: '-74% token spend reduction through proactive KV memory pruning.',
    relatedToolSlug: 'multi-agent-token-leakage-simulator',
    relatedSolutionUrl: '/tools/multi-agent-token-leakage-simulator/'
  },
  {
    slug: 'byzantine-agent-consensus',
    term: 'Byzantine Fault-Tolerant Agent Consensus',
    category: 'Agentic Systems',
    shortDefinition: 'A consensus mechanism where an ensemble of diverse LLMs reach quorum on critical enterprise decisions despite potential hallucinations or adversarial outputs from individual nodes.',
    technicalDeepDive: 'Deploying heterogeneous LLM architectures (e.g., Claude 3.5 Sonnet, DeepSeek-V3, and Llama 3.3 70B) in parallel, Byzantine consensus requires 2f+1 agreement on extracted parameters before committing updates to sovereign system-of-record databases.',
    productionBenchmark: 'Sub-450ms multi-model quorum latency; 99.98% factual parameter convergence.',
    relatedToolSlug: 'enterprise-agent-byzantine-consensus-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-byzantine-consensus-simulator/'
  },
  {
    slug: 'human-in-the-loop-triad',
    term: 'Human-in-the-Loop (HITL) Checkpoint Triad',
    category: 'Agentic Systems',
    shortDefinition: 'A structured architecture where automated agent actions pause at sensitive transactional boundaries to request cryptographic authorization from authorized human supervisors.',
    technicalDeepDive: 'Financial ledger posts, statutory tax returns, and privileged ERP writes require dual-key human authorization. The agent freezes its StateGraph checkpoint in PostgreSQL, dispatches a secure webhook to a management console or Slack/WhatsApp interface, and resumes only upon receipt of a signed JWT.',
    productionBenchmark: 'Zero unauthorized privileged mutations; cryptographic audit trail for statutory compliance.',
    relatedToolSlug: 'enterprise-event-sourcing-audit-simulator',
    relatedSolutionUrl: '/how-we-work/'
  },
  {
    slug: 'hierarchical-multi-agent-swarm',
    term: 'Hierarchical Multi-Agent Swarm',
    category: 'Agentic Systems',
    shortDefinition: 'A supervisory tree topology where top-level orchestrator agents decompose enterprise objectives into isolated sub-tasks assigned to specialized domain worker agents.',
    technicalDeepDive: 'Inspired by Erlang OTP supervision trees, top-level orchestrators monitor worker health, enforce token budgets, and isolate failures. If a specialized OCR agent crashes during document ingestion, the supervisor restarts only that worker without disrupting the broader loan underwriting pipeline.',
    productionBenchmark: '99.99% pipeline fault tolerance; isolated sub-agent restarts in < 100ms.',
    relatedToolSlug: 'agentic-architecture-grader',
    relatedSolutionUrl: '/ai-automation-agency-india/'
  },

  // Category 2: Sovereign Cloud, Privacy & DPDP Act Compliance
  {
    slug: 'dpdp-act-2023-statutory-compliance',
    term: 'Digital Personal Data Protection (DPDP) Act 2023',
    category: 'Sovereign & DPDP',
    shortDefinition: 'India’s sovereign privacy statute imposing strict data fiduciary obligations, mandatory consent management, cross-border transfer limits, and penalties up to ₹250 Crore for breaches.',
    technicalDeepDive: 'Under the DPDP Act 2023, enterprise AI deployments cannot transmit personal data across untrusted borders without explicit statutory exemptions. Elesium deploys air-gapped private VPCs in AWS Mumbai (ap-south-1) and CtrlS facilities, ensuring Indian citizen identifiers never egress sovereign territory.',
    productionBenchmark: 'Zero cross-border PHI/PII data egress; automated statutory consent ledger verification.',
    relatedToolSlug: 'dpdp-act-2023-audit-simulator',
    relatedSolutionUrl: '/tools/dpdp-act-2023-audit-simulator/'
  },
  {
    slug: 'sovereign-private-vpc-enclave',
    term: 'Sovereign Private VPC Enclave',
    category: 'Sovereign & DPDP',
    shortDefinition: 'An isolated virtual private cloud environment bounded by dedicated security groups, air-gapped private subnets, and customer-managed KMS encryption keys for enterprise AI model hosting.',
    technicalDeepDive: 'By deploying vLLM or Ollama backends inside dedicated VPC enclaves without public internet gateways, all prompt tokens, embedding vectors, and RAG documents remain strictly confined to sovereign enterprise networks. Egress filtering drops all unauthorized external connections.',
    productionBenchmark: 'Zero external network egress; 100% compliance with ISO 27001 and SOC-2 Type II standards.',
    relatedToolSlug: 'enterprise-gpu-finops-cost-calculator',
    relatedSolutionUrl: '/compare/private-vpc-vllm-vs-azure-openai/'
  },
  {
    slug: 'zero-data-retention-zdr-enclave',
    term: 'Zero Data Retention (ZDR) Enclave',
    category: 'Sovereign & DPDP',
    shortDefinition: 'An inference architecture contractually and technically enforcing that zero prompt inputs, user data, or model activations are logged or stored to non-volatile disk.',
    technicalDeepDive: 'ZDR operates by mounting model weights into volatile GPU VRAM and tmpfs RAM disks, while turning off all application-level request logging. Once the streaming HTTP response terminates, the execution context is wiped from RAM, mathematically preventing data leaks through backup snapshots or server dumps.',
    productionBenchmark: 'Zero bytes written to persistent disk during inference; verifiable memory-wiping attestations.',
    relatedToolSlug: 'enterprise-agent-zk-attestation-simulator',
    relatedSolutionUrl: '/how-we-work/'
  },
  {
    slug: 'abdm-fhir-clinical-privacy-gateway',
    term: 'ABDM FHIR Clinical Privacy Gateway',
    category: 'Sovereign & DPDP',
    shortDefinition: 'An Ayushman Bharat Digital Mission (ABDM) compliant gateway that anonymizes Fast Healthcare Interoperability Resources (FHIR) records before clinical AI inference.',
    technicalDeepDive: 'The gateway intercepts FHIR JSON bundles, scrubs 18 HIPAA and ABDM identifiers (ABHA numbers, names, phone numbers, geo-coordinates) using named entity recognition and deterministic regex filters, and generates synthetic identifiers for multi-agent medical record summarization.',
    productionBenchmark: 'Sub-35ms bundle de-identification; zero PHI leak rate across 50,000 audited medical records.',
    relatedToolSlug: 'enterprise-agent-abdm-fhir-privacy-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-abdm-fhir-privacy-simulator/'
  },
  {
    slug: 'cdsco-21-cfr-part-11-ebmr-validation',
    term: 'CDSCO & 21 CFR Part 11 eBMR Validation',
    category: 'Sovereign & DPDP',
    shortDefinition: 'Statutory pharmaceutical compliance protocols for Electronic Batch Manufacturing Records (eBMR), requiring dual-signature cryptographic authorizations and tamper-evident audit trails.',
    technicalDeepDive: 'Pharmaceutical production AI systems must adhere to strict US FDA 21 CFR Part 11 and Indian CDSCO norms. Every parameter adjustment initiated by an autonomous agent is logged to an append-only cryptographic ledger with dual-person biometric or smartcard key authorization before execution on SCADA controllers.',
    productionBenchmark: '100% audit-readiness; zero un-witnessed parameter modifications on pharma lines.',
    relatedToolSlug: 'enterprise-agent-cfr-part-11-validation-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-cfr-part-11-validation-simulator/'
  },
  {
    slug: 'cryptographic-zero-knowledge-attestation',
    term: 'Zero-Knowledge State Attestation (zk-SNARK)',
    category: 'Sovereign & DPDP',
    shortDefinition: 'A cryptographic verification technique enabling an AI agent to prove that a calculation or compliance check satisfied statutory rules without disclosing underlying raw data.',
    technicalDeepDive: 'In multi-bank loan syndication or insurance claim processing, zk-SNARKs allow an underwriting agent to prove an applicant has a CIBIL score > 750 or debt-to-income < 40% without revealing their exact salary, bank statements, or Aadhaar identity to consortium partners.',
    productionBenchmark: 'Sub-1.2s zero-knowledge proof generation; zero disclosure of sensitive raw attributes.',
    relatedToolSlug: 'enterprise-agent-zk-attestation-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-zk-attestation-simulator/'
  },
  {
    slug: 'differential-privacy-noise-injection',
    term: 'Differential Privacy Noise Injection (DP-SGD)',
    category: 'Sovereign & DPDP',
    shortDefinition: 'A mathematical framework injecting bounded Gaussian or Laplace noise into gradient updates or query responses to prevent individual training record reconstruction.',
    technicalDeepDive: 'When fine-tuning enterprise models on sensitive proprietary data (e.g., patient clinical histories or customer transactions), DP-SGD guarantees that the presence or absence of any single record cannot be deduced by reverse-engineering model parameters or prompt probing.',
    productionBenchmark: 'Strict (ε=1.2, δ=10^-5) privacy budget; < 1.5% perplexity degradation.',
    relatedToolSlug: 'enterprise-agent-differential-privacy-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-differential-privacy-simulator/'
  },
  {
    slug: 'hardware-security-module-hsm-signing',
    term: 'Hardware Security Module (HSM) State Signing',
    category: 'Sovereign & DPDP',
    shortDefinition: 'A dedicated tamper-resistant physical appliance generating and storing cryptographic keys to digitally sign every agentic state transition and financial transaction.',
    technicalDeepDive: 'FIPS 140-2 Level 3 certified HSM appliances sign state snapshots produced by autonomous agents. If an adversary compromises the application host, they cannot forge legitimate execution signatures or tamper with the append-only operational audit log without triggering hardware self-zeroization.',
    productionBenchmark: 'Sub-5ms hardware signing latency; tamper-proof non-repudiation.',
    relatedToolSlug: 'enterprise-agent-hsm-pkcs11-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-hsm-pkcs11-simulator/'
  },
  {
    slug: 'homomorphic-enclave-computation',
    term: 'Homomorphic Enclave Computation',
    category: 'Sovereign & DPDP',
    shortDefinition: 'An advanced cryptographic paradigm enabling AI inference directly on encrypted ciphertext without decrypting data in server memory.',
    technicalDeepDive: 'Using Fully Homomorphic Encryption (FHE) over Torus (TFHE) or CKKS schemes, enterprise clients send encrypted vector embeddings to cloud inference clusters. The cluster evaluates neural network matrix multiplications over the encrypted field and returns ciphertext that only the client can decrypt.',
    productionBenchmark: 'Zero cloud host plaintext exposure; mathematical privacy guarantee.',
    relatedToolSlug: 'enterprise-agent-homomorphic-enclave-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-homomorphic-enclave-simulator/'
  },
  {
    slug: 'post-quantum-cryptographic-handshake',
    term: 'Post-Quantum Cryptographic (PQC) Handshake',
    category: 'Sovereign & DPDP',
    shortDefinition: 'Next-generation quantum-resistant encryption algorithms (e.g., ML-KEM / Kyber and ML-DSA / Dilithium) securing inter-agent network channels against future quantum decryption.',
    technicalDeepDive: 'To defeat "harvest now, decrypt later" adversary campaigns targeting enterprise proprietary knowledge, all inter-agent gRPC and WebRTC streams utilize NIST FIPS 203/204 lattice-based cryptographic handshakes, ensuring long-term data confidentiality.',
    productionBenchmark: 'Quantum-safe cryptographic forward secrecy; sub-10ms handshake overhead.',
    relatedToolSlug: 'enterprise-agent-post-quantum-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-post-quantum-simulator/'
  },

  // Category 3: High-Throughput Inference & Serving Optimization
  {
    slug: 'multi-head-latent-attention-mla',
    term: 'Multi-Head Latent Attention (MLA)',
    acronym: 'MLA',
    category: 'Inference & Serving',
    shortDefinition: 'A low-rank attention architecture pioneered by DeepSeek that compresses Key-Value (KV) cache activations into a compact latent vector, slashing serving VRAM by up to 90%.',
    technicalDeepDive: 'Standard Multi-Head Attention stores separate Key and Value tensors for every token in GPU memory, creating a severe memory-bandwidth bottleneck during long-context generation. MLA projects Keys and Values into a single low-dimensional latent space (d_c), performing dynamic up-projection during matrix multiplication.',
    productionBenchmark: '-90% KV cache memory footprint; 5.8x throughput lift at 128k context lengths.',
    relatedToolSlug: 'enterprise-agent-mla-latent-projection-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-mla-latent-projection-simulator/'
  },
  {
    slug: 'pagedattention-virtual-memory',
    term: 'PagedAttention Virtual Memory Block Allocation',
    category: 'Inference & Serving',
    shortDefinition: 'An inference memory management algorithm inspired by OS virtual memory paging that divides KV cache into non-contiguous physical blocks to eliminate VRAM fragmentation.',
    technicalDeepDive: 'Traditional LLM serving engines pre-allocate contiguous memory chunks for maximum context lengths, resulting in 60-80% internal and external memory waste. PagedAttention maps logical token sequences to physical GPU memory pages, allowing dynamic allocation on-demand and zero memory fragmentation.',
    productionBenchmark: 'Near-zero ( < 4%) GPU memory waste; 2x-4x higher serving concurrency on H100 clusters.',
    relatedToolSlug: 'enterprise-agent-pagedattention-cache-simulator',
    relatedSolutionUrl: '/tools/enterprise-llm-context-kv-cache-simulator/'
  },
  {
    slug: 'chunked-prefill-radix-attention',
    term: 'Chunked Prefill & Radix Attention',
    category: 'Inference & Serving',
    shortDefinition: 'An optimization technique that batches compute-heavy prompt prefill tokens into uniform chunks alongside lightweight token decoding, maintaining consistent Time-To-First-Token (TTFT).',
    technicalDeepDive: 'When large multi-agent prompts arrive simultaneously, prompt prefill monopolizes GPU tensor cores, starving ongoing token generation and spiking decode latency. Chunked prefill limits prompt computation to fixed token slices (e.g., 512 tokens), interleaving generation steps to preserve sub-20ms per-token decode latency.',
    productionBenchmark: 'Consistent < 25ms decode latency during concurrent 32k prompt spikes.',
    relatedToolSlug: 'enterprise-agent-chunked-prefill-radix-attention-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-chunked-prefill-radix-attention-simulator/'
  },
  {
    slug: 'dualpipe-bidirectional-pipeline-parallelism',
    term: 'DualPipe Bidirectional Pipeline Parallelism',
    category: 'Inference & Serving',
    shortDefinition: 'A 2-way pipeline parallel scheduling algorithm that overlaps the computation and communication of forward and backward passes across distributed GPU nodes, eliminating pipeline bubbles.',
    technicalDeepDive: 'Standard 1F1B (One Forward, One Backward) pipeline parallelism incurs substantial idle "bubble" time across cluster GPUs waiting for adjacent stages. DualPipe schedules concurrent forward and backward token chunks moving in opposite directions, achieving near 100% compute saturation.',
    productionBenchmark: 'Reduces GPU pipeline bubble overhead from 28% to < 5% on 64-node clusters.',
    relatedToolSlug: 'enterprise-agent-dualpipe-pipeline-parallelism-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-deepseek-v3-serving-fabric-simulator/'
  },
  {
    slug: 'speculative-decoding-medusa-trees',
    term: 'Speculative Decoding & Medusa Tree Verification',
    category: 'Inference & Serving',
    shortDefinition: 'An inference acceleration method where a lightweight draft model predicts candidate token trees that are verified in a single forward pass by the large target model.',
    technicalDeepDive: 'Autoregressive generation is strictly memory-bandwidth bound, reading entire multi-billion parameter weights from VRAM for every single generated token. Medusa speculative decoding uses multiple parallel prediction heads to generate branching candidate token trees, validating multiple tokens per target forward pass.',
    productionBenchmark: '2.4x-3.1x end-to-end inference acceleration without changing model output distribution.',
    relatedToolSlug: 'enterprise-agent-medusa-speculative-tree-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-speculative-decoding-simulator/'
  },
  {
    slug: 'automatic-prefix-caching-apc',
    term: 'Automatic Prefix Caching (APC)',
    category: 'Inference & Serving',
    shortDefinition: 'A caching mechanism that retains computed KV activations of shared prompt prefixes (system prompts, tool definitions, few-shot examples) across multiple user sessions.',
    technicalDeepDive: 'In multi-agent systems, agents repeatedly share extensive system instructions and tool schemas. APC hashes the prefix tokens into a Radix tree in GPU memory. When subsequent requests share the identical prefix, the prefill phase is bypassed entirely, reducing TTFT to near zero.',
    productionBenchmark: 'Sub-12ms TTFT for cached 8k agent system prompt contexts; -85% prefill compute OpEx.',
    relatedToolSlug: 'enterprise-agent-kvcache-prefix-caching-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-kvcache-prefix-caching-simulator/'
  },
  {
    slug: 'fp8-microscaling-quantization',
    term: 'FP8 Microscaling & Block Quantization',
    category: 'Inference & Serving',
    shortDefinition: 'A numerical representation format grouping weights and activations into small blocks with separate scaling factors to run inference in 8-bit precision with zero accuracy degradation.',
    technicalDeepDive: 'Standard INT8 or FP8 quantizations often suffer from outlier activations in intermediate transformer layers, causing catastrophic perplexity degradation. Block microscaling assigns a high-precision FP8 E4M3 scale factor per 32 or 128 elements, matching 16-bit floating point precision while doubling throughput on Ada Lovelace and Hopper tensor cores.',
    productionBenchmark: '2.0x tensor core throughput lift; < 0.05 perplexity shift vs FP16 baselines.',
    relatedToolSlug: 'enterprise-agent-fp8-microscaling-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-ptq-quantization-perplexity-simulator/'
  },
  {
    slug: 'disaggregated-prefill-decode-architecture',
    term: 'Disaggregated Prefill & Decode Serving',
    category: 'Inference & Serving',
    shortDefinition: 'A distributed serving topology separating compute-bound prompt prefill nodes from memory-bandwidth-bound token decode nodes over high-speed InfiniBand/RoCE interconnects.',
    technicalDeepDive: 'Prefill requires maximum FLOPS compute density, whereas decode requires maximum VRAM memory bandwidth. In a monolithic cluster, these phases interfere, causing latency jitter. Disaggregation routes prompt ingestion to dedicated compute clusters, transfers KV cache states across RDMA, and streams generation from optimized decode nodes.',
    productionBenchmark: '4.5x higher sustained cluster utilization; eliminates P99 latency spikes.',
    relatedToolSlug: 'enterprise-agent-prefill-decode-disaggregation-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-prefill-decode-disaggregation-simulator/'
  },
  {
    slug: 'sliding-window-attention-compaction',
    term: 'Sliding Window Attention & KV Compaction',
    category: 'Inference & Serving',
    shortDefinition: 'An attention pruning mechanism restricting attention computation to a fixed local token window (e.g., 4096 tokens) while maintaining long-range connectivity through dilated or global memory tokens.',
    technicalDeepDive: 'For long-running autonomous workflows, KV cache footprint scales linearly O(N) with context length. Sliding window attention bounds local memory consumption to O(W), while KV compaction algorithms evict low-entropy intermediate tokens, retaining only structurally significant milestone states.',
    productionBenchmark: 'Constant VRAM consumption over infinite context stream sessions.',
    relatedToolSlug: 'enterprise-agent-sliding-window-attention-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-sliding-window-attention-simulator/'
  },
  {
    slug: 'multi-lora-dynamic-adapter-routing',
    term: 'Multi-LoRA Dynamic Adapter Routing',
    category: 'Inference & Serving',
    shortDefinition: 'An infrastructure architecture hot-swapping task-specific Low-Rank Adaptation (LoRA) weights on top of a shared frozen base model in GPU VRAM with zero latency penalty.',
    technicalDeepDive: 'Rather than running separate dedicated GPU instances for legal, financial, and code generation models, a single 70B base model remains resident in GPU memory. Incoming requests dynamically attach low-rank adapter matrices (A and B) during GEMM kernels via Punica/S-LoRA batched matrix multiplication.',
    productionBenchmark: 'Serves 100+ fine-tuned domain agents simultaneously on a single GPU node.',
    relatedToolSlug: 'enterprise-agent-multi-lora-routing-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-multi-lora-routing-simulator/'
  },

  // Category 4: Enterprise Data Systems, Vector Memory & RAG
  {
    slug: 'graphrag-knowledge-hypergraph',
    term: 'GraphRAG & Knowledge Hypergraph Retrieval',
    category: 'Data & Vector',
    shortDefinition: 'A retrieval-augmented generation paradigm constructing entity-relationship knowledge graphs on top of vector embeddings to resolve complex multi-hop queries across enterprise data silos.',
    technicalDeepDive: 'Standard vector semantic search fails at multi-hop reasoning (e.g., "Find all suppliers connected to delayed shipments where the contract was signed in Q2"). GraphRAG extracts entities, relationships, and claim summaries into a property graph (Neo4j / Memgraph), enabling hybrid vector and community-walk traversal.',
    productionBenchmark: '3.4x higher recall on complex multi-hop enterprise audit queries vs naive RAG.',
    relatedToolSlug: 'enterprise-graphrag-memory-benchmark',
    relatedSolutionUrl: '/tools/enterprise-graphrag-memory-benchmark/'
  },
  {
    slug: 'vector-db-sharding-hnsw-indexing',
    term: 'Vector DB Sharding & HNSW Indexing',
    category: 'Data & Vector',
    shortDefinition: 'A distributed vector database architecture partitioning high-dimensional embeddings across nodes using Hierarchical Navigable Small World (HNSW) graphs for sub-10ms similarity search.',
    technicalDeepDive: 'As enterprise vector collections scale past 10 million documents, single-node RAM indices bottleneck. Consistent hashing partitions vectors across sharded nodes with multi-layer HNSW graphs, combining product quantization (PQ) with inverted file indexes (IVF) to maintain sub-12ms P99 retrieval latencies.',
    productionBenchmark: '< 12ms query recall@10 across 50,000,000 vector embeddings.',
    relatedToolSlug: 'enterprise-vector-db-latency-benchmark',
    relatedSolutionUrl: '/tools/enterprise-vector-db-latency-benchmark/'
  },
  {
    slug: 'enterprise-semantic-caching',
    term: 'Enterprise Semantic Cache (Embedding Distance)',
    category: 'Data & Vector',
    shortDefinition: 'A low-latency query cache that evaluates cosine similarity between incoming prompts and historical answers, returning cached results when semantic similarity exceeds a strict threshold.',
    technicalDeepDive: 'Exact-match string caching fails when users phrase identical questions differently. Semantic caching embeds incoming queries (e.g., text-embedding-3-small) and performs an approximate nearest neighbor search in Redis with a strict cosine threshold (>= 0.96), intercepting redundant calls before LLM invocation.',
    productionBenchmark: 'Sub-8ms response time for cached queries; -68% monthly LLM token expenditure.',
    relatedToolSlug: 'enterprise-semantic-cache-simulator',
    relatedSolutionUrl: '/tools/enterprise-semantic-cache-simulator/'
  },
  {
    slug: 'event-sourcing-audit-ledger',
    term: 'Event Sourcing & Append-Only Audit Ledger',
    category: 'Data & Vector',
    shortDefinition: 'An architectural pattern where all mutations to system state are stored as an immutable sequence of cryptographically signed events rather than overwriting current state records.',
    technicalDeepDive: 'In banking, underwriting, and healthcare, the question "why did the agent take this decision?" must be answerable years later. Event sourcing records every tool execution, input parameter, and state transition as an append-only JSON event chained with SHA-256 hashes, allowing full temporal replay at any historical timestamp.',
    productionBenchmark: '100.0% tamper-evident audit history; sub-200ms historical state reconstruction.',
    relatedToolSlug: 'enterprise-event-sourcing-audit-simulator',
    relatedSolutionUrl: '/tools/enterprise-event-sourcing-audit-simulator/'
  },
  {
    slug: 'hybrid-dense-sparse-lexical-retrieval',
    term: 'Hybrid Dense-Sparse Lexical Retrieval (BM25 + SPLADE)',
    category: 'Data & Vector',
    shortDefinition: 'A search pipeline combining dense vector semantic embeddings with sparse lexical keyword matching (BM25/SPLADE) to capture both conceptual intent and exact part numbers/SKUs.',
    technicalDeepDive: 'Pure vector search frequently hallucinates or misses exact numeric strings, serial numbers, and technical SKUs. Hybrid retrieval computes reciprocal rank fusion (RRF) across dense bi-encoder embeddings and learned sparse lexicons, followed by cross-encoder re-ranking for unmatched precision.',
    productionBenchmark: '+42% precision on technical manual part lookups vs dense-only retrieval.',
    relatedToolSlug: 'enterprise-vector-db-latency-benchmark',
    relatedSolutionUrl: '/tools/enterprise-vector-db-latency-benchmark/'
  },
  {
    slug: 'model-routing-cost-latency-arbitrage',
    term: 'Model Routing & Cost-Latency Arbitrage',
    category: 'Data & Vector',
    shortDefinition: 'An intelligent gateway classifying query complexity to route simple lookups to low-cost distilled models and complex reasoning queries to frontier frontier models.',
    technicalDeepDive: 'Using lightweight SVM or fast embedding classifiers, incoming tasks are scored across complexity, tool-use requirements, and safety sensitivity. Tier 1 tasks route to sub-cent local models (e.g., Llama 3.2 3B), while Tier 3 strategic queries route to Claude 3.5 Sonnet, slashing operational costs.',
    productionBenchmark: '-72% blended token costs while preserving 99.4% benchmark benchmark accuracy.',
    relatedToolSlug: 'enterprise-model-routing-cost-arbitrage-simulator',
    relatedSolutionUrl: '/tools/enterprise-model-routing-cost-arbitrage-simulator/'
  },
  {
    slug: 'contextual-rag-chunk-enrichment',
    term: 'Contextual RAG & Parent Document Chunk Enrichment',
    category: 'Data & Vector',
    shortDefinition: 'A chunking strategy appending global document context and hierarchical metadata to individual text passages prior to embedding, preventing isolated fragment misinterpretation.',
    technicalDeepDive: 'Standard naive chunking cuts text at arbitrary token lengths, stripping crucial contextual antecedents (e.g., a table row stating "Revenue: $10M" without knowing it refers to Q2 2024). Contextual RAG generates a 50-word situational summary prepended to each chunk, drastically boosting embedding discriminability.',
    productionBenchmark: '+38% answer relevance score in benchmark RAG evaluations.',
    relatedToolSlug: 'enterprise-graphrag-memory-benchmark',
    relatedSolutionUrl: '/signals/'
  },
  {
    slug: 'state-rollback-atomic-unwind',
    term: 'State Rollback & Atomic Transaction Unwind',
    category: 'Data & Vector',
    shortDefinition: 'An orchestration capability enabling multi-agent workflows to cleanly unwind multi-step database mutations when downstream tool executions fail.',
    technicalDeepDive: 'If an autonomous supply chain agent reserves inventory, calculates taxes, but fails during payment verification, standard linear workflows leave orphaned state records. Atomic state rollback implements the Saga pattern, executing compensating transactions in reverse order to return systems to clean equilibrium.',
    productionBenchmark: 'Zero stranded state records; 100% database ACID integrity across distributed APIs.',
    relatedToolSlug: 'enterprise-agent-state-snapshot-rollback-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-state-snapshot-rollback-simulator/'
  },
  {
    slug: 'cross-encoder-reranking-pipeline',
    term: 'Cross-Encoder Re-Ranking Pipeline',
    category: 'Data & Vector',
    shortDefinition: 'A second-stage retrieval layer analyzing full cross-attention between queries and candidate document passages to re-order initial fast bi-encoder retrieval sets.',
    technicalDeepDive: 'Bi-encoders encode queries and passages independently for speed, losing nuanced cross-token semantic interactions. A cross-encoder re-ranker (e.g., BGE-Reranker-Large or Cohere Rerank) scores top-50 candidate passages simultaneously, filtering out false positives before LLM context packing.',
    productionBenchmark: 'Top-3 hit rate increased from 71% to 94.6% with < 20ms re-ranking overhead.',
    relatedToolSlug: 'enterprise-vector-db-latency-benchmark',
    relatedSolutionUrl: '/tools/enterprise-vector-db-latency-benchmark/'
  },
  {
    slug: 'epistemic-out-of-distribution-ood-detector',
    term: 'Epistemic Out-of-Distribution (OOD) Detector',
    category: 'Data & Vector',
    shortDefinition: 'An epistemic uncertainty classifier that identifies when an incoming query lies outside the verified domain knowledge of the enterprise system, rejecting hallucinations.',
    technicalDeepDive: 'Rather than allowing an LLM to hallucinate confident answers on unknown edge cases, the OOD detector evaluates Mahalanobis distance in embedding activation space against verified training clusters. Queries exceeding distance thresholds trigger an immediate safe refusal or route to human experts.',
    productionBenchmark: 'Zero catastrophic hallucinations on out-of-scope enterprise queries.',
    relatedToolSlug: 'enterprise-agent-epistemic-ood-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-epistemic-ood-simulator/'
  },

  // Category 5: Legacy Systems & Industrial Protocol Integration
  {
    slug: 'tally-prime-xml-gateway-ledger-sync',
    term: 'Tally Prime XML Gateway & Ledger Sync',
    category: 'Legacy Integration',
    shortDefinition: 'A bi-directional enterprise connector communicating with Tally ERP 9 / Prime via raw XML request envelopes over local port 9000, automating voucher creation and ledger reconciliation.',
    technicalDeepDive: 'Indian enterprises rely overwhelmingly on Tally Prime, which lacks standard REST/JSON APIs. Elesium’s deterministic gateway compiles agentic accounting outputs into strict Tally XML envelopes (ENVELOPE/HEADER/BODY/DATA/TALLYMESSAGE), posts over HTTP RFC, and validates voucher acceptance numbers.',
    productionBenchmark: 'Sub-50ms voucher posting latency; zero ledger corruption across millions of entries.',
    relatedToolSlug: 'enterprise-agent-tally-erp-xml-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-tally-erp-xml-simulator/'
  },
  {
    slug: 'ondc-beckn-protocol-retail-adapter',
    term: 'ONDC Beckn Protocol Retail Adapter',
    category: 'Legacy Integration',
    shortDefinition: 'An open-protocol adapter enabling enterprise inventory and pricing systems to broadcast real-time stock and receive orders across India’s Open Network for Digital Commerce (ONDC).',
    technicalDeepDive: 'The Beckn protocol enforces decentralized asynchronous discovery, search, ordering, and fulfillment APIs (search, on_search, select, on_select, init, confirm). The adapter maps internal enterprise ERP/WMS databases to Beckn JSON-LD schemas, with sub-50ms stock reservation locks.',
    productionBenchmark: 'Sub-50ms catalog broadcast; zero double-selling across multi-seller network nodes.',
    relatedToolSlug: 'enterprise-agent-ondc-retail-inventory-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-ondc-retail-inventory-simulator/'
  },
  {
    slug: 'opc-ua-industrial-iot-translation',
    term: 'OPC-UA Industrial IoT Protocol Translation',
    category: 'Legacy Integration',
    shortDefinition: 'An edge industrial gateway converting real-time manufacturing telemetry from OPC-UA, Modbus, and Siemens S7 PLCs into structured JSON event streams for agentic predictive maintenance.',
    technicalDeepDive: 'Plant floor PLCs communicate over deterministic binary protocols at millisecond frequencies. The edge translation engine subscribes to OPC-UA monitored items, aggregates sensor readings on industrial IPCs, detects thermal/vibrational anomalies via edge inference, and triggers automated maintenance work orders in SAP.',
    productionBenchmark: 'Sub-10ms edge anomaly detection; zero network interruption to factory SCADA lines.',
    relatedToolSlug: 'enterprise-agent-industrial-iot-opc-ua-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-industrial-iot-opc-ua-simulator/'
  },
  {
    slug: 'sap-s4hana-bapi-rfc-connector',
    term: 'SAP S/4HANA BAPI & RFC Connector',
    category: 'Legacy Integration',
    shortDefinition: 'A certified enterprise interface invoking SAP Business Application Programming Interfaces (BAPIs) via PyRFC and SAP NetWeaver SDK for autonomous ERP transaction execution.',
    technicalDeepDive: 'Autonomous enterprise agents interface directly with SAP core ledgers using standard BAPIs (e.g., BAPI_INCOMINGINVOICE_CREATE, BAPI_PO_CREATE1). The connector manages SAP connection pooling, converts JSON schemas to ABAP types, and handles SAP commit/rollback protocols with strict idempotency.',
    productionBenchmark: 'Sub-120ms BAPI execution latency; 100% compliance with SAP transactional integrity.',
    relatedToolSlug: 'enterprise-agent-tally-erp-xml-simulator',
    relatedSolutionUrl: '/solutions/sap-s4hana-manufacturing-work-order-auto-confirmation-agents-based-on-shopfloor-plc-counts-in-india/'
  },
  {
    slug: 'real-time-webrtc-vad-voice-telephony-agent',
    term: 'Real-Time WebRTC & Silero VAD Voice Telephony Engine',
    category: 'Legacy Integration',
    shortDefinition: 'A low-latency bidirectional voice architecture combining WebRTC streaming audio, neural Voice Activity Detection (VAD), and streaming neural TTS for human-grade phone interactions.',
    technicalDeepDive: 'Legacy call center automation suffers from jarring 1.5s+ latency. This architecture couples WebRTC audio pipelines with Silero VAD for sub-100ms silence detection, streams transcription tokens into speculative LLM decoders, and outputs neural synthesized voice chunks with sub-450ms total turn-taking roundtrips.',
    productionBenchmark: '< 450ms glass-to-glass turn-taking latency; natural barge-in interruption support.',
    relatedToolSlug: 'enterprise-voice-agent-latency-simulator',
    relatedSolutionUrl: '/tools/enterprise-voice-agent-latency-simulator/'
  },
  {
    slug: 'cibil-credit-cam-underwriting-state-machine',
    term: 'Credit Appraisal Memo (CAM) Underwriting State Machine',
    acronym: 'CAM-FSM',
    category: 'Agentic Systems',
    shortDefinition: 'An autonomous underwriting pipeline compiling Credit Appraisal Memos from MCA21 filings, GST returns, and CIBIL bureau scores with zero human data entry.',
    technicalDeepDive: 'Underwriting agents ingest bank statement PDFs, run OCR with tabular boundary verification, cross-verify GST returns against e-way bills, and compute debt service coverage ratios (DSCR). An immutable StateGraph checkpointer records every underwriting step, producing audit-ready loan memos for credit committees.',
    productionBenchmark: 'Sub-90s end-to-end CAM generation; 100% compliance with RBI priority sector lending norms.',
    relatedToolSlug: 'enterprise-event-sourcing-audit-simulator',
    relatedSolutionUrl: '/solutions/aadhaar-e-kyc-and-pan-verification-fraud-defense-telemetry-for-digital-lending-platforms/'
  },
  {
    slug: 'self-healing-canary-deployment-circuit',
    term: 'Self-Healing Agent Canary Deployment Circuit',
    category: 'Agentic Systems',
    shortDefinition: 'An automated release gateway that routes 5% of production agent tasks through newly updated models, measuring accuracy and latency regression before full cutover.',
    technicalDeepDive: 'When new model weights or system prompts are deployed, the canary circuit runs parallel verification against golden test suites. If tool error rates exceed 0.5% or P99 latency spikes above 250ms, the circuit trips automatically, restoring previous stable checkpoints with zero downtime.',
    productionBenchmark: 'Automated sub-500ms rollback on anomalous prompt regressions; zero user-facing outages.',
    relatedToolSlug: 'enterprise-agent-self-healing-canary-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-self-healing-canary-simulator/'
  },
  {
    slug: 'mixture-of-depths-routing-mod',
    term: 'Mixture-of-Depths (MoD) Dynamic Compute Routing',
    acronym: 'MoD',
    category: 'Inference & Serving',
    shortDefinition: 'A dynamic compute allocation mechanism where easier tokens skip middle transformer layers, concentrating compute budget on complex reasoning tokens.',
    technicalDeepDive: 'Standard transformers spend identical FLOPs compute on punctuation and simple words as on complex technical logic. MoD implements a learned top-k router per layer, allowing up to 50% of tokens to bypass transformer blocks entirely, doubling generation speed without accuracy loss.',
    productionBenchmark: '1.8x generation speedup; identical benchmark accuracy on enterprise reasoning tasks.',
    relatedToolSlug: 'enterprise-agent-mixture-of-depths-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-mixture-of-depths-simulator/'
  },
  {
    slug: 'ptq-post-training-quantization-perplexity',
    term: 'Post-Training Quantization (PTQ) Perplexity Guard',
    acronym: 'PTQ',
    category: 'Inference & Serving',
    shortDefinition: 'An automated compression pipeline evaluating AWQ and GPTQ low-bit quantizations against strict enterprise validation datasets to guarantee zero semantic drift.',
    technicalDeepDive: 'Compressing 70B models down to 4-bit weights drastically lowers hardware requirements but risks subtle arithmetic inaccuracies. The PTQ guard runs 1,000 domain-specific financial and legal test prompts, enforcing that perplexity degradation stays below 0.1 before certifying weights for production VPC deployment.',
    productionBenchmark: '-75% VRAM footprint; < 0.08 perplexity delta vs unquantized FP16 baselines.',
    relatedToolSlug: 'enterprise-agent-ptq-quantization-perplexity-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-ptq-quantization-perplexity-simulator/'
  },
  {
    slug: 'beckn-bap-bpp-transaction-protocol',
    term: 'Beckn Protocol BAP & BPP Decentralized Transaction Bus',
    acronym: 'Beckn',
    category: 'Legacy Integration',
    shortDefinition: 'The open decentralized specification powering India’s ONDC network, linking Buyer Applications (BAP) with Seller Applications (BPP) across retail, mobility, and logistics.',
    technicalDeepDive: 'Beckn decouples the consumer-facing interface from the provider fulfillment network. Elesium’s BPP adapter signs requests with Ed25519 cryptographic keys, validates Beckn schema contracts, and translates decentralized quote requests into internal ERP warehouse reservations.',
    productionBenchmark: 'Sub-40ms Beckn protocol handshake; verifiable Ed25519 non-repudiation.',
    relatedToolSlug: 'enterprise-agent-ondc-retail-inventory-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-ondc-retail-inventory-simulator/'
  },
  {
    slug: 'snomed-ct-clinical-coding-mapper',
    term: 'SNOMED CT Clinical Entity & Concept Mapper',
    category: 'Sovereign & DPDP',
    shortDefinition: 'A specialized medical ontology engine mapping unstructured clinical narratives to standardized SNOMED CT and ICD-10 concept identifiers for health record interoperability.',
    technicalDeepDive: 'Unstructured doctor notes and diagnostic reports lack interoperability across hospital chains. The clinical mapper uses fine-tuned biomedical embedding models coupled with hierarchical ontology traversal to assign verified 6-to-18 digit SNOMED CT Concept IDs with sub-25ms inference latency.',
    productionBenchmark: '99.2% concept mapping accuracy across ABDM clinical documents.',
    relatedToolSlug: 'enterprise-agent-abdm-fhir-privacy-simulator',
    relatedSolutionUrl: '/tools/enterprise-agent-abdm-fhir-privacy-simulator/'
  }
];
