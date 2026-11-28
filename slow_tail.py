import sqlite3
con = sqlite3.connect("data/audit.db")
rows = con.execute(
    "select case_id, latency_ms, input_tokens from results "
    "where run_id='run_20261118_021953_c80e1b' order by latency_ms desc limit 8"
).fetchall()
for r in rows: print(r)