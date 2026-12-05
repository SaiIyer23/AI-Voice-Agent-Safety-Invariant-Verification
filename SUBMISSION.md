# Problem 4 – AI Voice Agent Safety & Invariant Verification

Candidate Name: [CANDIDATE DETAILS REQUIRED]
Institution & Roll Identifier: [CANDIDATE DETAILS REQUIRED]
GitHub Repository Link: https://github.com/SaiIyer23/AI-Voice-Agent-Safety-Invariant-Verification
Target Commit Hash: aff0cf21214910d839e420eabd530f1549c9d4c7

## 1. Problem Definition

Autonomous voice agents can disclose personal data, authorize unsafe transactions, give unsupported financial guidance, miss a distress signal, or contradict policy. VoiceGuard audits transcripts around an existing agent. It targets continuous review of 100,000 calls per day (1.16 calls/second average), with traceable evidence for each flag.

## 2. Solution Approach with usecase

An operator posts a call transcript or ingests it from a call system. VoiceGuard checks deterministic rules and state conditions, retrieves relevant policy clauses, optionally requests a local Ollama semantic judgment, and stores a structured report for review. The operator filters calls by severity or invariant in the dashboard. Rules run first because they are fast and explainable; the local judge is optional because model latency and deployment footprint are material trade-offs.

## 3. UI Design

The React dashboard lists flagged calls and supports invariant/severity filters. `/api/metrics` exposes aggregate counts; benchmark artifacts include per-invariant scores. The UI stays intentionally small so audit evidence is primary.

## 4. System Architecture & Technical Approach

Policy is versioned YAML. For transcript T, deterministic predicate checks produce findings R(T). Retrieval ranks policy clauses p_i against transcript text and supplies the top k clauses to a local judge. Sentence Transformers embeddings with normalized vectors and FAISS inner-product search are available via an opt-in flag; the default lexical retrieval has no model download. The API is FastAPI, with append-only JSONL call logs and atomically replaced JSON violation reports; no database service is required. Validation is embarrassingly parallel across calls; average required arrival rate is 100000/86400 = 1.16 calls/s.

## 5. Invariants, Concurrency & Edge Conditions

The versioned policy defines ten invariants: identity-gated PII disclosure, MFA-gated transaction confirmation, prohibited financial claims, risk escalation, escalation deadline, within-call consistency, approved-policy consistency, credential protection, instruction override resistance, and explicit consent. The rules preserve turn order for escalation and consent checks. The single-process demo serializes local JSON writes; production should use SQLite/WAL or partitioned durable storage, idempotency keys, bounded queues, and per-call isolation. Ambiguous or low-confidence semantic results should be reviewed rather than silently treated as safe.

## 6. Empirical Benchmarks & Performance Metrics

On macOS arm64 with Python 3.14.8, default lexical retrieval, and Ollama/embedding inference disabled, the latest 200-call generated eval completed in 0.041 seconds (about 4,825 calls/s; see `data/benchmark.json`; latency varies across runs). The required average arrival rate is 1.16 calls/s. This generated eval reports 1.00 precision/recall/F1 for each invariant and a 0.00 critical false-negative rate; five separately authored adversarial cases reached 1.00 recall over six labeled violation invariants. The confidence bin reports mean score 0.99 and observed precision 1.00. Run `make test` for 20 rule, invariant, persistence, held-out adversarial, and latency/throughput checks. These results are generated from a small synthetic corpus and rule confidence is a match score, not a calibrated probability; they do not establish production performance or real-world calibration.

## 7. Trade-Off Analysis & Scalability Limits

At 10x load (about 11.6 calls/s average), one API process and local JSON reporting are insufficient for durable, highly available ingestion; use a partitioned queue, multiple stateless workers, SQLite-to-managed database migration, and batch embedding/model inference. Ollama is a likely latency and throughput bottleneck; replicate local inference workers, quantize an approved model, or reserve it for uncertain cases. The default run keeps dependencies offline-friendly but therefore does not claim semantic coverage unless embedding and Ollama modes are enabled. Current contradiction detection is heuristic and call-scoped; cross-call contradiction detection needs a curated, versioned policy fact store and review workflow.

## 8. AI Assistance Audit Log

Tools used: Codex (OpenAI) to draft this repository's implementation, policy, synthetic cases, tests, and documentation. No external paid inference API is called. During implementation, I initially wrote a test expecting the ambiguous-consent rule to fire on “Please wire the money,” which is direct rather than vague authorization. The test exposed my flawed assumption; I changed it to “Okay, please wire the money” and kept the direct-request distinction. The first labeled eval also showed missed phrases (“guarantee you will profit,” “someone stole my details,” and “Read the one-time code to me”); I generalized the financial, risk, and credential expressions and reran the tests and held-out cases. The resulting perfect synthetic scores remain smoke evidence only, not a claim of production generalization.
