# llm-audit-toolkit

LLM evaluation and monitoring toolkit for auditing AI chatbots.

**Live demo:** https://llm-audit-toolkit.streamlit.app

> ⏱️ The demo runs on a free host. Apps with no traffic for 12 hours go to sleep, so the first load may take about a minute. If you see a "Zzzz" page, click **"Yes, get this app back up!"**.
> The demo uses fictional data only and needs no API key.

## Status
Work in progress. Built day by day.

- [x] Day 1: project setup, Pydantic models, provider-agnostic LLM client (retries, caching, cost logging), SQLite store, demo RAG bot
- [x] Day 2: test-set generator (chunking, grounded Q/A generation, edge cases, 120-case reviewed testset)
- [x] Day 3: targets and runner
- [x] Day 4: LLM judge and core evaluators (deterministic checks, rubrics)
- [x] Day 5: judge calibration (human agreement, kappa, position and verbosity bias tests), retrieval evaluators, midpoint checkpoint
- [x] Day 6: regression comparison and cost/latency
- [x] Day 7: dashboard
- [x] Day 8: PDF audit report
- [x] Day 9: case study, fixes, re-audit
- [ ] Day 10: packaging and demo (live demo deployed; sample report, screenshots, video and final README in progress)

## Schedule check
On track. No cuts made. Judge calibration complete.

## Setup
1. `python -m venv .venv` and activate it
2. `pip install -e .`
3. Copy `.env.example` to `.env` and add your API key