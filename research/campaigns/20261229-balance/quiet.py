"""quiet.py : the lines of PLAN_quiet.json -> quiet.json. STOP = a round HOLD (hold.py) >= 150 that is also >= 3 x as long as a plain ring of its largest length would hold (R^2/2 falling by 1.42 per unit, as in the calm white)"""
import json, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "20261228-taiji-ring")]
from hold import hold
D = {f.stem: json.loads(f.read_text()) for f in sorted((H / "quiet").glob("*.json"))}; S = {}
def best(o):
    b = None
    for r in o["rings"]:
        h = hold(r)
        if h[0] < 30: continue
        i = int(h[1] - r["t0"]); hi = max(r["L"][i:i + h[0]]); p = (hi * .75 / 2 / np.pi) ** 2 / 2 * .36 / 1.42; q = dict(held=h[0], start=h[1], length=h[2], taiji=h[3], round=h[4], times_plain=round(h[0] / p, 1), end=r["end"], before=r["L"][max(0, i - 40):i:10], during=r["L"][i:i + h[0]:20], after=r["L"][i + h[0]:][::20]); q["stop"] = bool(h[0] >= 150 and h[0] >= 3 * p)
        if b is None or (q["stop"], q["held"]) > (b["stop"], b["held"]): b = q
    return b
for k, o in D.items(): S[k] = best(o); print(k, S[k], flush=True)
for w in ("b0.5c-1.0", "b0.25c-1.4"):
    v = [S[k] for k in S if k.startswith("new-" + w)]; n = sum(bool(x and x["stop"]) for x in v); print("Q2", w, f"{n}/{len(v)}")
v = [S[k] for k in S if k.startswith("new-")]; n = sum(bool(x and x["stop"]) for x in v); print("Q2 all:", n, "of", len(v), "->", "it comes again" if n >= 3 else "was a chance" if n == 0 else "rare")
q = [x["taiji"] for x in v if x and x["stop"]]; print("Q3 taiji:", q, None if len(q) < 3 else bool(np.median(q) >= .8)); (H / "quiet.json").write_text(json.dumps(S, indent=1))
