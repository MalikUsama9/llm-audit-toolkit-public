import sqlite3, sys, os
sys.path.insert(0, "src")
import audit.compare as cmp

DB = "data/audit.db"
A = "run_20261117_110249_a29a22"   # baseline
B = "run_20261118_021953_c80e1b"   # after

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
orig = cmp.load_outcomes
os.makedirs("results", exist_ok=True)

for split in ("dev", "heldout"):
    ids = {r[0] for r in con.execute("select id from cases where split=?", (split,))}
    def filtered(db, run_id, _ids=ids):
        out = orig(db, run_id)
        return {k: v for k, v in out.items() if (k[0] if isinstance(k, tuple) else k) in _ids}
    cmp.load_outcomes = filtered
    try:
        res = cmp.compare_runs(con, A, B)
    finally:
        cmp.load_outcomes = orig
    text = f"SPLIT: {split} ({len(ids)} cases)\n" + cmp.format_table(res)
    path = f"results/compare_{split}.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    print("saved", path, "\n" + "=" * 60)
