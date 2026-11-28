import sqlite3
c = sqlite3.connect("data/audit.db")
for rid in ("run_20261117_110249_a29a22", "run_20261118_021953_c80e1b"):
    print(rid, c.execute(
        "select c.split, count(distinct r.case_id) from cases c "
        "join results r on r.case_id = c.id where r.run_id = ? group by c.split", (rid,)).fetchall())
print("origins:", c.execute("select origin, split, count(*) from cases group by origin, split").fetchall())
print("score values:", c.execute("select metric, value, count(*) from scores group by metric, value").fetchall())
