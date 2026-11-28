import sqlite3
c = sqlite3.connect("data/audit.db")
B, A = "run_20261117_110249_a29a22", "run_20261118_021953_c80e1b"

def pct(v, p):
    v = sorted(v); k = (len(v) - 1) * p / 100; f = int(k); cc = min(f + 1, len(v) - 1)
    return v[f] + (v[cc] - v[f]) * (k - f)

for name, rid in (("BEFORE", B), ("AFTER", A)):
    print("==", name, rid)
    rows = c.execute(
        "select cs.split, cs.category, s.value from scores s join cases cs on cs.id = s.case_id "
        "where s.run_id = ? and s.metric in ('correctness', 'refusal')", (rid,)).fetchall()
    for sp in ("all", "dev", "heldout"):
        sel = [r for r in rows if sp == "all" or r[0] == sp]
        n = len(sel)
        p = sum(r[2] == 1.0 for r in sel)
        pa = sum(r[2] == 0.5 for r in sel)
        fl = sum(r[2] == 0.0 for r in sel)
        print(f"{sp:<8} n={n} passed={p} partial={pa} failed={fl} rate={100*p/n:.1f}%")
    cats = {}
    for _, cat, v in rows:
        d = cats.setdefault(cat, [0, 0])
        d[1] += 1
        d[0] += (v == 1.0)
    print("categories:", {k: str(v[0]) + "/" + str(v[1]) for k, v in sorted(cats.items())})
    res = c.execute("select latency_ms, input_tokens, output_tokens, error from results where run_id = ?", (rid,)).fetchall()
    ok = [r for r in res if not r[3] and r[0] is not None]
    lat = [r[0] for r in ok]
    print("results =", len(res), "errors =", len(res) - len(ok),
          "input_tokens =", sum(r[1] or 0 for r in ok), "output_tokens =", sum(r[2] or 0 for r in ok))
    fast = sorted(x for x in lat if x <= 10000)
    print(f"latency p50={pct(lat,50):.0f} p95={pct(lat,95):.0f} | over10s={len(lat)-len(fast)} | "
          f"without slow: p50={fast[len(fast)//2]:.0f} p95={fast[int(len(fast)*0.95)]:.0f} n={len(fast)}")
