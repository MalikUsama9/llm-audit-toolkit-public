import sqlite3, random
from math import comb

c = sqlite3.connect("data/audit.db")
B, A = "run_20261117_110249_a29a22", "run_20261118_021953_c80e1b"
rows = c.execute(
    "select s1.metric, cs.split, s1.value, s2.value "
    "from scores s1 join scores s2 on s1.case_id = s2.case_id and s1.metric = s2.metric "
    "join cases cs on cs.id = s1.case_id "
    "where s1.run_id = ? and s2.run_id = ? and s1.metric in ('correctness', 'refusal')",
    (B, A)).fetchall()

def flip_p(f, b):
    n = f + b
    if n == 0:
        return 1.0
    k = min(f, b)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)

def boot(d, n=10000):
    rnd = random.Random(0)
    m = len(d)
    ms = sorted(sum(rnd.choice(d) for _ in range(m)) / m for _ in range(n))
    return ms[int(0.025 * n)], ms[int(0.975 * n)]

for metric in ("correctness", "refusal"):
    for sp in ("all", "dev", "heldout"):
        sel = [r for r in rows if r[0] == metric and (sp == "all" or r[1] == sp)]
        if not sel:
            continue
        d = [int(a == 1.0) - int(b == 1.0) for _, _, b, a in sel]
        n = len(d)
        pb = sum(1 for r in sel if r[2] == 1.0)
        pa = sum(1 for r in sel if r[3] == 1.0)
        f = d.count(1)
        br = d.count(-1)
        lo, hi = boot(d)
        print(f"{metric:<12}{sp:<8} n={n:<3} before {pb}/{n} after {pa}/{n} "
              f"delta {100*(pa-pb)/n:+.1f}% CI [{100*lo:+.1f}, {100*hi:+.1f}] "
              f"fixed {f} broken {br} p={flip_p(f, br):.3f}")
