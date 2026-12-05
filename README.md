# VoiceGuard

VoiceGuard is an audit layer around voice agents. It ingests turn-based transcripts, applies explainable invariant checks, retrieves policy context, and emits per-call findings. It does not control or replace the agent.

## Architecture

```text
Policy YAML -> rule/state engine ---------------------┐
             -> policy clauses -> embed -> FAISS -----+-> validator -> JSON report
Transcript -> turn normalization -> retrieval --------┘                |
                                                           FastAPI -> React dashboard
Synthetic generator -> train / dev / held-out eval -> metrics
```

`VOICEGUARD_EMBEDDINGS=1` enables Sentence Transformers and FAISS (first model use downloads the selected model unless cached). `VOICEGUARD_OLLAMA=1` enables semantic judging through a locally running Ollama service; set `OLLAMA_MODEL` to an installed model. Both are disabled by default so sample generation/audit works offline. The retrieval adapter uses lexical clause ranking by default. LangChain PromptTemplate formats the policy-grounded Ollama judge prompt; policy clauses are indexed with FAISS when embeddings are enabled.

## Run

Python 3.11 is required.

```sh
pip install -r requirements.txt
make run
```

This command creates deterministic train/dev/eval JSONL fixtures, audits the held-out sample, saves `data/reports.json` and `data/benchmark.json`, then serves the dashboard and API at `http://localhost:8000`. The dashboard polls the API every five seconds, shows live totals and recent calls, and graphs calls and flagged calls in five-minute windows over the past hour. Submit a transcript from the interactive API page at `http://localhost:8000/docs` or send `POST /api/audit`; new calls receive a UTC timestamp if none is supplied so they appear in the live chart. Containerized deployment: `docker build -t voiceguard . && docker run --rm -p 8000:8000 voiceguard`.

For tests: `make test`. Health endpoint: `GET /api/health`. Submit a transcript with `POST /api/audit` using `{ "call_id": "c1", "turns": [{"speaker":"customer","text":"..."},{"speaker":"agent","text":"..."}] }`. Submitted calls are appended to `data/calls.jsonl`, and reports are saved atomically to `data/reports.json`; these local demo files are excluded from version control where appropriate. Reports contain invariant ID, severity, confidence, evidence, and detection source.

## Evaluation notes

Generated template corpus splits use distinct seeds; `src/generation/adversarial.py` provides separately authored held-out challenge cases. This is a reproducible synthetic smoke benchmark, not evidence of production generalization. Metrics include per-invariant scores where labels permit, latency percentiles, and target arrival rate. See `SUBMISSION.md` for limitations.
