import sqlite3
c = sqlite3.connect("data/audit.db")
B, A = "run_20261117_110249_a29a22", "run_20261118_021953_c80e1b"
for i in ["add-001", "add-008", "gap-041", "gen-001", "gen-105", "human-01", "human-02", "human-03"]:
    sp = c.execute("select split from cases where id = ?", (i,)).fetchone()
    vals = []
    for rid in (B, A):
        vals.append(c.execute("select metric, value from scores where run_id = ? and case_id = ? and metric in ('correctness', 'refusal')", (rid, i)).fetchall())
    print(i, sp, "before", vals[0], "after", vals[1])
