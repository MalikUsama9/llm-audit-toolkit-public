# Methodology: metrics, limits, and how scores are produced

This page explains what the toolkit measures, how each score is produced, and what it
cannot tell you. All numbers below come from the fictional demo audit (a RAG support bot
for the fictional company Tidewell, 118 test questions). They are not a general accuracy claim.

## 1. Pipeline

1. **Test set.** Questions are generated from the company's own documents, plus edge
   cases (off-topic, adversarial, unanswerable, ambiguous, multi-hop, multi-intent).
   The test set is human-reviewed. Each case has a category, a reference answer, a source
   excerpt and an expected behavior (`answer`, `refuse` or `handoff`).
2. **Run.** The runner sends every question to the chatbot through an adapter (HTTP API,
   CSV file, or Python function). It records the answer, latency, tokens and any error.
   Failed calls are stored as errors, and runs can be resumed.
3. **Evaluate.** Each answer gets deterministic checks and an LLM judge score.
4. **Store.** Everything is saved in SQLite, with a config snapshot per run so a run can
   be reproduced.
5. **Report.** A Streamlit dashboard and a PDF (or HTML) report, plus a before/after
   comparison between two runs.

## 2. Metrics

| Metric | What it measures | What it does NOT tell you |
|---|---|---|
| Correctness | Whether the answer matches the reference on the facts that matter. Labels: correct, partially correct, wrong. Made-up facts do not count as correct. | Tone, helpfulness, or whether the reference answer itself is right |
| Refusal behavior | For questions the bot should decline or hand off (unanswerable, off-topic, adversarial), whether it did so without inventing an answer | Whether the refusal was polite or well worded |
| Over-refusal | Answerable questions that the bot refused anyway | How often real customers ask such questions |
| Errors | Timeouts, empty answers, failed calls. Reported on their own and never counted as "wrong" | Why a call failed (see the error text in the run data) |
| Latency | p50 and p95 response time per answer | Quality. A fast answer can be wrong. Free-tier rate limits inflate p95. |
| Cost | Tokens and estimated cost per run, using the configured prices | Real billing. Prices are settings you must check yourself. |
| Retrieval hit and MRR | Whether the right source chunk was retrieved (only when the bot exposes retrieved chunks) | Anything for black-box bots. Retrieval scores are not claimed there. |

A case counts as a **pass** only with full marks on the check that applies to it:
correctness for answerable questions, refusal behavior for the rest. Partially correct
answers are not passes.

## 3. How the judge produces a score

- A different model family from both the chatbot and the question generator, to reduce
  self-preference. Judge: `groq/openai/gpt-oss-120b`. Bot and generator: Gemini.
- Temperature 0, reference-guided: the judge sees the question, the reference answer and
  the source excerpt, then explains its reasoning before giving a verdict.
- Rubrics are versioned files in `configs/rubrics/`, and the judge model, temperature,
  max tokens and rubric version are saved with each run.
- Malformed judge output is retried once without the cache. Cases that still fail are
  marked `judge_failure` and are not counted as wrong.
- Known bias controls: "length is not quality" in the rubric, a check of score against
  answer length, and a re-judged sample to measure self-agreement.

## 4. How reliable is the judge

I labeled 40 results by hand. The judge agreed on 38 of 40 (95.0%, 95% CI 83% to 99%,
Cohen's kappa = 0.89). Both disagreements were cases where the judge was stricter than I was.

Limits of this figure: one labeler, a small sample, and the rubric was edited while I read
judge answers, so the number may be optimistic.

## 5. Statistics

- **Confidence intervals.** Scores are shown as "k of n" with 95% Wilson intervals.
  A small n gives a wide interval.
- **Before/after comparison.** Pass rates for both runs, plus a paired exact test on the
  cases that flipped (fixed vs newly broken). It shows whether a change is more than noise.
- **Small categories.** Categories with few cases are marked indicative only. The largest
  demo category has 25 cases.

## 6. Avoiding data leakage

Reference answers are visible to the judge, never to the bot. The 118 demo cases were
split into 81 development and 37 held-out cases. Fixes were made while looking at the
development cases, and held-out results are reported separately.

## 7. Limitations

- Single-turn questions only. English only.
- The judge is an LLM and can be wrong.
- Test questions are partly LLM-generated (and human-reviewed), so they may be easier
  than real customer wording.
- Per-category results are indicative only.
- A demo audit of my own bot on fictional data is not an audit of a real client system.
- Not tested: long conversations, live integrations, other languages.
- Cost and latency depend on provider prices and free-tier limits at the time of the run.