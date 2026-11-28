import sqlite3
con = sqlite3.connect("data/audit.db")
tables = [r[0] for r in con.execute("select name from sqlite_master where type='table'")]
print("tables:", tables)
for t in tables:
    cols = [r[1] for r in con.execute(f"pragma table_info({t})")]
    print(f"\n{t}: {cols}")
    if "run" in t.lower():
        for row in con.execute(f"select * from {t} order by rowid desc limit 5"):
            print(row)