# llm-audit-toolkit

LLM evaluation and monitoring toolkit for auditing AI chatbots.

**Live demo:** https://llm-audit-toolkit.streamlit.app

> ⏱️ The demo runs on a free host. Apps with no traffic for 12 hours go to sleep, so the first load may take about a minute. If you see a "Zzzz" page, click **"Yes, get this app back up!"**.
> The demo uses fictional data only and needs no API key.

**Video walkthrough:** TODO add link

## What it does
You point the toolkit at a chatbot. It asks the bot every question in a test set, scores the answers with deterministic checks and an LLM judge, saves everything in SQLite, compares two runs, and builds a dashboard and a PDF report.

## Architecture

```mermaid
flowchart TD
    A["Client docs / FAQs"] --> B["1. Test-set generator"]
    B --> C["testset.jsonl<br/>118 cases, 60 marked reviewed"]
    C --> D["3. Runner<br/>async, retries, cache"]
    E["2. Target adapter<br/>HTTP / File / Python"] <--> D
    D --> F["4. Evaluators<br/>deterministic + LLM judge + retrieval"]
    F --> G[("5. SQLite store")]
    G --> H["6. Regression compare"]
    G --> I["7. Streamlit dashboard + PDF report"]
```

## Screenshots

**Overview** (after run `run_20261118_021953_c80e1b`). The headline is correctness only: 55 of 75 scored cases (73.3%, 95% CI 62.4% to 82.0%). Refusal cases are scored separately.
![Dashboard overview](docs/img/01_overview.png)

**Scores by category**
![Category breakdown](docs/img/02_categories.png)

**Failure explorer** (bot answer, reference answer and judge reasoning side by side)
![Failure explorer](docs/img/03_failure.png)

**Run comparison** (baseline vs. after, fixed and newly broken cases)
![Run comparison](docs/img/04_compare.png)

**PDF report, executive summary** (after run). The recommendations pages are AI-drafted and need human review before delivery.
![Report summary](docs/img/05_report_summary.png)

Full sample report: [examples/sample_report.pdf](examples/sample_report.pdf)

## Results

Demo target: a RAG support bot for a fictional shop (Tidewell Home). Test set: 118 cases in 9 categories, split into 81 dev and 37 held-out. 60 of the 118 cases are marked as reviewed. Judge: `groq/openai/gpt-oss-120b`, a different model family from the bot.

**Baseline vs. after.** The change was `top_k` 4 → 8 plus a prompt that asks one clarifying question when a question is vague. A case counts as a pass only with a full score. Partial answers do not count. Intervals are 95% Wilson.

| Slice | Baseline | After |
|---|---|---|
| Overall | 88/118 = 74.6% [66.0–81.6] | 95/118 = 80.5% [72.4–86.6] |
| Dev | 62/81 = 76.5% [66.2–84.4] | 66/81 = 81.5% [71.7–88.4] |
| Held-out | 26/37 = 70.3% [54.2–82.5] | 29/37 = 78.4% [62.8–88.6] |

- Correctness (n = 75): 52 → 55 fully correct. Refusal (n = 43): 36 → 40 passes.
- The overall intervals overlap, so the gain is suggestive, not proven.
- The clearest effect is on ambiguous questions: 4/8 → 8/8 (small category, indicative only).
- Some categories got worse: numeric_policy 13/15 → 12/15 and paraphrased 13/20 → 12/20. Every category has fewer than 30 cases.
- Paired comparison on the same cases: correctness (n=75) 52 ? 55 fully correct, 7 cases fixed and 4 newly broken, exact flip test p � 0.55 (not significant). Clarification/refusal (n=43) 36 ? 40, 4 fixed and 0 broken, p � 0.125 (few flips, low power).
- Cost of the new prompt: human-04 ("got a code for first time buyers") now gets a clarifying question instead of the WELCOME10 answer, so the clarifying rule sometimes triggers when it shouldn't.

**Judge vs. human agreement.** On 24 human-labeled cases (correct / partial / wrong), the judge agreed 22 times: 91.7% (95% CI 74.2–97.7%), Cohen's kappa 0.862. Both disagreements were cases where the judge was stricter than the human. With only 24 labels, and rubrics edited along the way, treat this as approximate.

**Latency and tokens.**
- The baseline run was served from cache, so its latency is not comparable.
- After run, live, all 118 answers: p50 1.73 s, p95 69.7 s.
- 23 answers took over 10 s. Without them: p50 1.49 s, p95 4.20 s (n = 95). I did not confirm the cause. Rate limiting on a free tier is my guess.
- Input tokens: 44,593 → 77,238 (+73%). Output tokens: 4,264 → 3,356 (−21%).
- Cost per run: not reported (two scripts gave different dollar estimates; tokens are the reliable measure).

## Limitations
- Results come from one test set, scored by an automated judge.
- Single-turn questions only.
- Categories with fewer than 20 cases are indicative only.
- 58 of the 118 test cases are not marked as reviewed.

## Status
Work in progress. Built day by day.

- [x] Day 1: project setup, Pydantic models, provider-agnostic LLM client (retries, caching, cost logging), SQLite store, demo RAG bot
- [x] Day 2: test-set generator (chunking, grounded Q/A generation, edge cases, 118-case testset)
- [x] Day 3: targets and runner
- [x] Day 4: LLM judge and core evaluators (deterministic checks, rubrics)
- [x] Day 5: judge calibration (human agreement, kappa, position and verbosity bias tests), retrieval evaluators, midpoint checkpoint
- [x] Day 6: regression comparison and cost/latency
- [x] Day 7: dashboard
- [x] Day 8: PDF audit report
- [x] Day 9: case study ([docs/case_study.md](docs/case_study.md)), fixes, re-audit
- [ ] Day 10: packaging and demo (live demo deployed; screenshots and sample report added; video in progress)

## Setup
1. `python -m venv .venv` and activate it
2. `pip install -e .`
3. Copy `.env.example` to `.env` and add your API key
4. Run the dashboard: `streamlit run app/dashboard.py`