import sqlite3
con = sqlite3.connect("data/audit.db")
rid = "run_20261118_021953_c80e1b"
rows = con.execute(
    "select rowid, case_id, latency_ms from results where run_id=? order by rowid", (rid,)
).fetchall()
slow = [r for r in rows if r[2] > 10_000]
print("answers over 10 s:", len(slow), "of", len(rows))
print("positions in run order:", [r[0] - rows[0][0] for r in slow])
fast = sorted(r[2] for r in rows if r[2] <= 10_000)
n = len(fast)
print("without the slow ones: p50 %.0f ms, p95 %.0f ms (n=%d)" % (fast[n // 2], fast[int(n * 0.95)], n))