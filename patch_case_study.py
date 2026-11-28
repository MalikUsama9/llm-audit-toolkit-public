p = "docs/case_study.md"
t = open(p, encoding="utf-8").read()

old1 = "The held-out intervals overlap heavily, which is consistent with noise. That is not a formal paired test. [TODO: add the paired comparison and flip test for the held-out cases only, and for the dev cases only, from the `audit compare --details` output.]"
new1 = """The held-out intervals overlap heavily, which is consistent with noise. The paired comparison by split is below. The intervals in this table come from a separate bootstrap script, so they can differ slightly from the toolkit's all-cases intervals further down.

| Split | Metric | n | Before | After | Change | 95% CI | Fixed / broken | Flip test p |
|---|---|---|---|---|---|---|---|---|
| Held-out | correctness | 24 | 15/24 | 17/24 | +8.3% | 0.0% to +20.8% | 2 / 0 | 0.500 |
| Held-out | refusal/clarify | 13 | 11/13 | 12/13 | +7.7% | 0.0% to +23.1% | 1 / 0 | 1.000 |
| Dev | correctness | 51 | 37/51 | 38/51 | +2.0% | −9.8% to +13.7% | 5 / 4 | 1.000 |
| Dev | refusal/clarify | 30 | 25/30 | 28/30 | +10.0% | 0.0% to +23.3% | 3 / 0 | 0.250 |

On held-out, 3 cases were fixed and none broke, but with only 24 and 13 cases per metric, neither result is distinguishable from noise. All 4 correctness regressions are in the dev set."""

old2 = '- **The clarification rule over-triggers.** For human-04 it asked a question when the answer was available, and human-02 ("do i have to pay to ship a return back") also gets a clarifying question in the after run instead of the $6.50 return-label answer. Paraphrased'
new2 = "- **The clarification rule can over-trigger.** For human-04 it asked a question when the answer was available. Paraphrased"

old3 = "which is 3 more cases out of 37. The gain is within noise."
new3 = "which is 3 more cases out of 37 (3 fixed, 0 broken). The gain is within noise."

for name, old, new in (("held-out table", old1, new1), ("human-02 sentence", old2, new2), ("opening paragraph", old3, new3)):
    if old in t:
        t = t.replace(old, new)
        print("patched:", name)
    else:
        print("NOT FOUND:", name)
open(p, "w", encoding="utf-8").write(t)

q = "day9_notes.md"
n = open(q, encoding="utf-8").read()
oldc = "Cost per answer: +31% (top_k 4 -> 8; input tokens +73%, output tokens -21%)."
newc = "Cost per answer: +47% at the toolkit's configured rates ($0.0062 -> $0.0091 per run; input tokens +73%, output tokens -21%)."
if oldc in n:
    open(q, "w", encoding="utf-8").write(n.replace(oldc, newc))
    print("patched: day9_notes cost line")
else:
    print("NOT FOUND: day9_notes cost line")
