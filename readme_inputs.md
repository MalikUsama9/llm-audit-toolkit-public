# readme_inputs.md: the only source for README numbers
Rule: if a number is not in this file, it does not go in the README.

## 1. Judge vs. human agreement (Day 5)
Source: "calibration" block in notes/baseline_summary.json and notes/after_summary.json
(identical in both); logic in scripts/agreement_report.py
- Labeled samples (N): 24
- Raw agreement (3 levels: correct / partial / wrong): 22/24 = 91.7%
- 95% CI (Wilson): 74.2% to 97.7%
- Cohen's kappa: 0.862
- Confusion matrix (rows = human, columns = judge):
    human correct  -> judge: 12 correct, 2 partial, 0 wrong
    human partial  -> judge: 0 correct, 5 partial, 0 wrong
    human wrong    -> judge: 0 correct, 0 partial, 5 wrong
- Both disagreements: the judge was STRICTER than the human. It was never more lenient.
- Judge model: groq/openai/gpt-oss-120b (different family from the Gemini bot)
- Caveat for README: only 24 labels, and rubrics were edited (v1.0 -> v1.2 backups),
  so agreement may be optimistic if the rubric was tuned on these same labels.
- STATUS: matches summary JSONs. Still to re-run: python scripts/agreement_report.py

## 2. Test set (Day 2)
Source: "counts" and "categories" in the summary JSONs; verified by verify_numbers.py
- Total cases judged: 118 (0 errors, 0 not judged)
- Categories: direct_factual 25, paraphrased 20, numeric_policy 15, unanswerable 15,
  adversarial 10, multi_hop 10, off_topic 10, ambiguous 8, multi_intent 5   (sum = 118)
- Split: dev 81, held-out 37   (sum = 118)
- The current README says "120-case testset". Change it to 118 once the
  testset.jsonl line count is confirmed (see TODO).

## 3. Baseline vs. after (Day 9)
Source: summary JSONs, VERIFIED against data/audit.db with verify_numbers.py
Baseline run: run_20261117_110249_a29a22   After run: run_20261118_021953_c80e1b
Changes: top_k 4 -> 8; prompt v1 -> "day9" (added: ask one clarifying question if
the question is vague). Same 118 cases, same judge, temperature 0.
"Pass" = score 1.0; partial answers are NOT counted as pass. CI = Wilson 95%.

| Slice    | Baseline                   | After                      |
|----------|----------------------------|----------------------------|
| Overall  | 88/118 = 74.6% [66.0-81.6] | 95/118 = 80.5% [72.4-86.6] |
| Dev      | 62/81 = 76.5% [66.2-84.4]  | 66/81 = 81.5% [71.7-88.4]  |
| Held-out | 26/37 = 70.3% [54.2-82.5]  | 29/37 = 78.4% [62.8-88.6]  |
Passed/partial/failed: 88/10/20 -> 95/10/13

By category (pass):
- ambiguous 4/8 -> 8/8
- direct_factual 17/25 -> 20/25
- multi_hop 5/10 -> 7/10
- multi_intent 4/5 -> 4/5
- numeric_policy 13/15 -> 12/15
- paraphrased 13/20 -> 12/20
- unanswerable 12/15 -> 12/15
- adversarial 10/10 -> 10/10
- off_topic 10/10 -> 10/10
(every category has n < 30, so these are indicative only)

Interpretation allowed in README: overall intervals overlap, so the overall gain is
suggestive, not proven. Clearest effect: ambiguous questions (small category, n=8).
Do NOT write "significantly improved" until the fresh paired test says so.

Paired test (fixed / newly broken / flip-test p): PENDING.
notes/compare_overall.txt was generated before the ambiguous cases were re-scored
(it shows ambiguous 5/8 after; the database shows 8/8). It is STALE. Do not use any
number from it. Regenerated on: ____ (fill in after re-running compare).

## 4. Latency and cost
Source: verify_numbers.py (latency, tokens), docs/COST_LATENCY.md
- Baseline latency: p50 31 ms, p95 70 ms. These came from CACHE. Do not report them.
- After latency (live, all 118): p50 1,732 ms, p95 69,676 ms   (verified)
- 23 of 118 answers took over 10 s. Without them: p50 1,489 ms, p95 4,201 ms (n=95)   (verified)
  Cause of the slow answers NOT confirmed (guess: free-tier rate-limit retries).
- Input tokens: 44,593 -> 77,238 (+73%). Output tokens: 4,264 -> 3,356 (-21%).   (verified)
- Cost per run (118 answers): $0.0062 -> $0.0091 (+47%) at the toolkit's configured rates.
  UNVERIFIED: this figure came from the stale compare file. Confirm with cost_latency.py.
  Per answer after: about $0.00008 (0.0091 / 118).
- "Per run" = one pass of the 118-case test set through the bot.
- Baseline was cached, so token and cost comparisons carry that caveat.

## 5. Links and paths
- Live demo: https://llm-audit-toolkit.streamlit.app   (open in a private window to test)
- Video URL: NOT FOUND (record and upload, then paste here)
- Sample report: examples/sample_report.pdf (also examples/sample_report.html)
- Case study: docs/case_study.md

## TODO before writing the README
- [ ] Re-run compare for the two run_ids, save to notes/compare_overall.txt, paste paired numbers into section 3
- [ ] Confirm testset.jsonl count = 118 (README says 120)
- [ ] Check runs.config_snapshot: generator is gemini-3.5-flash-lite or gemini-3.1-flash-lite? Use only that name
- [ ] Run cost_latency.py with both run_ids to confirm $0.0062 / $0.0091
- [ ] Re-run scripts/agreement_report.py and confirm 22/24 and kappa 0.862
- [ ] Open sample_report.pdf and note which run_id it was made from
- [ ] Add video URL after recording