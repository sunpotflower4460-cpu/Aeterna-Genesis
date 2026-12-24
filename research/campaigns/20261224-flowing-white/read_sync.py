"""read_sync.py : registered reading of PLAN_sync.json (Y1, Y2; births only listed) -> result_sync.json"""
import json
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
H = Path(__file__).resolve().parent; rng = np.random.default_rng(1); D = {k: json.loads((H / "evidence" / f"{k}.json").read_text()) for k in json.loads((H / "PLAN.json").read_text())["cases"]}; o = {}
def test(x, y, g, side, z=None, N=20000):
    x, y = (rankdata(v) for v in (x, y)); Z = np.c_[np.ones(len(x)), rankdata(z)] if z is not None else np.ones((len(x), 1)); res = lambda v: v - Z @ np.linalg.lstsq(Z, v, rcond=None)[0]; x, y = res(x), res(y); g = np.asarray(g); J = [np.where(g == u)[0] for u in np.unique(g)]; s = x @ y; c = 0
    for _ in range(N):
        w = y.copy()
        for j in J: w[j] = y[rng.permutation(j)]
        c += side * (x @ w) >= side * s - 1e-9
    return dict(rho=round(float(s / np.sqrt((x @ x) * (y @ y))), 3), p=(c + 1) / (N + 1), n=len(x))
X = [(r["beats"][0]["C2"], r["t"], r["log"][0][0], k, r["fate"] == "kept", r["beats"][0]["turns"]) for k, d in D.items() if d["ok"] for r in d["rings"] if r["beats"]]
o["Y1"] = {**test([x[0] for x in X], [x[1] for x in X], [x[3] for x in X], 1, [x[2] for x in X]), "C2_range": [min(x[0] for x in X), float(np.median([x[0] for x in X])), max(x[0] for x in X)], "kept": sum(x[4] for x in X), "turning": sum(x[5] != 0 for x in X)}
o["rings lost before a first window (no C2)"] = sum(not r["beats"] for d in D.values() for r in d["rings"])
B = [(d["X_sd"], np.mean([r["fate"] == "kept" for r in d["rings"]]), k.split("-")[0], len(d["rings"])) for k, d in D.items() if d["ok"] and d["rings"]]
o["Y2"] = {**test([b[0] for b in B], [b[1] for b in B], [b[2] for b in B], -1), "X_sd": {w: [round(b[0], 3) for b in B if b[2] == w] for w in ("none", "thick", "mid", "thin")}}
o["births listed only"] = {k: [round(d["X_sd"], 3), len(d["rings"])] for k, d in D.items()}
for k, v in o.items(): print(k, v)
(H / "result_sync.json").write_text(json.dumps(o, indent=1, default=int))
