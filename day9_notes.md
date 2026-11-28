Latency: baseline served from cache (p50 31 ms), so not comparable.
After run (live): p50 1.73 s, p95 69.7 s over all 118 answers.
23 of 118 answers took over 10 s, in short consecutive runs spread across the run;
likely free-tier rate-limit retries (not confirmed in logs). Excluding them: p50 1.49 s, p95 4.20 s (n=95).
Cost per answer: +31% (top_k 4 -> 8; input tokens +73%, output tokens -21%).