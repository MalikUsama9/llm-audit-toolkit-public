import json
import sqlite3
import sys

if len(sys.argv) < 3:
    raise SystemExit("Usage: python cost_latency.py <BEFORE_RUN_ID> <AFTER_RUN_ID>")

BEFORE, AFTER = sys.argv[1], sys.argv[2]
con = sqlite3.connect("data/audit.db")

# Fallback prices in USD per 1M tokens, used only if litellm doesn't know the model.
# Standard gemini/gemini-3.5-flash-lite rates: $0.30 input / $2.50 output per 1M tokens.
PRICE_IN, PRICE_OUT = 0.30, 2.50

try:
    from litellm import cost_per_token
except ImportError:
    cost_per_token = None


def pct(vals, p):
    v = sorted(vals)
    k = (len(v) - 1) * p / 100
    f = int(k)
    c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def token_cost(model, tin, tout):
    if cost_per_token:
        try:
            a, b = cost_per_token(model=model, prompt_tokens=tin, completion_tokens=tout)
            return a + b
        except Exception:
            pass
    if PRICE_IN is None or PRICE_OUT is None:
        raise SystemExit(
            f"litellm has no price for {model}; set PRICE_IN/PRICE_OUT at the top of the script."
        )
    return tin / 1e6 * PRICE_IN + tout / 1e6 * PRICE_OUT


def stats(run_id):
    row = con.execute(
        "select config_snapshot from runs where run_id=?", (run_id,)
    ).fetchone()
    if not row:
        raise SystemExit(f"run_id not found in runs table: {run_id}")
    snap = json.loads(row[0])
    model = snap["model"]
    rows = con.execute(
        "select latency_ms, input_tokens, output_tokens, error from results where run_id=?",
        (run_id,),
    ).fetchall()
    ok = [r for r in rows if not r[3] and r[0] is not None]
    if not ok:
        raise SystemExit(f"No successful rows with latency_ms for run_id: {run_id}")
    lat = [r[0] for r in ok]
    costs = [token_cost(model, r[1] or 0, r[2] or 0) for r in ok]
    return dict(
        model=model,
        top_k=snap.get("top_k"),
        prompt=snap.get("prompt_version"),
        rows=len(rows),
        errors=len(rows) - len(ok),
        p50_ms=pct(lat, 50),
        p95_ms=pct(lat, 95),
        min_ms=min(lat),
        under_100ms=sum(1 for x in lat if x < 100) / len(lat),
        avg_in_tok=sum(r[1] or 0 for r in ok) / len(ok),
        avg_out_tok=sum(r[2] or 0 for r in ok) / len(ok),
        cost_per_answer=sum(costs) / len(costs),
        total_cost=sum(costs),
    )


b, a = stats(BEFORE), stats(AFTER)
print(f"{'metric':<18}{'before':>14}{'after':>14}{'change':>10}")
for k in [
    "rows",
    "errors",
    "p50_ms",
    "p95_ms",
    "min_ms",
    "under_100ms",
    "avg_in_tok",
    "avg_out_tok",
    "cost_per_answer",
    "total_cost",
]:
    ch = f"{(a[k] - b[k]) / b[k] * 100:+.1f}%" if b[k] else "n/a"
    print(f"{k:<18}{b[k]:>14.6g}{a[k]:>14.6g}{ch:>10}")
print("\nbefore:", b["model"], "top_k", b["top_k"], "prompt", b["prompt"])
print("after: ", a["model"], "top_k", a["top_k"], "prompt", a["prompt"])