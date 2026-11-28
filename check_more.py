import sqlite3
from collections import Counter
c = sqlite3.connect("data/audit.db")
B, A = "run_20261117_110249_a29a22", "run_20261118_021953_c80e1b"

print("== cases whose score dropped (before -> after)")
rows = c.execute(
    "select s1.case_id, cs.split, cs.category, s1.metric, s1.value, s2.value "
    "from scores s1 join scores s2 on s1.case_id = s2.case_id and s1.metric = s2.metric "
    "join cases cs on cs.id = s1.case_id "
    "where s1.run_id = ? and s2.run_id = ? and s1.metric in ('correctness', 'refusal') "
    "and s2.value < s1.value order by s1.case_id", (B, A)).fetchall()
for r in rows:
    print(r)

print("== human-02 answers")
for rid in (B, A):
    r = c.execute("select answer from results where run_id = ? and case_id = 'human-02'", (rid,)).fetchone()
    print(rid[-6:], "->", r[0] if r else None)

print("== human labels vs judge")
print(c.execute("select label, count(*) from human_labels group by label").fetchall())
rows = c.execute(
    "select h.run_id, h.case_id, h.label, s.value from human_labels h "
    "join scores s on s.run_id = h.run_id and s.case_id = h.case_id "
    "and s.metric in ('correctness', 'refusal')").fetchall()
print(Counter((r[2], r[3]) for r in rows))
print("labelled cases:", len(set((r[0], r[1]) for r in rows)))
