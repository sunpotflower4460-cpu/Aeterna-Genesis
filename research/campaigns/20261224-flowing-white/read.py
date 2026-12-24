"""read.py : registered reading of PLAN.json -> result.json"""
import json, importlib.util
from math import comb
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent
E = H.parent / "20261224-limited-fuel"; sp = importlib.util.spec_from_file_location("rf", E / "read.py"); rf = importlib.util.module_from_spec(sp); sp.loader.exec_module(rf); swing, partial, g = rf.swing, rf.partial, rf.g
COL = ["soap", "cells", "useA", "useB", "waste", "flowA", "spreadA", "backA", "flowB", "spreadB", "backB", "through", "through_abs", "speed", "A", "B", "x", "y", "z"]; c = {k: i for i, k in enumerate(COL)}
C = json.loads((H / "PLAN.json").read_text())["cases"]; D = {}; bad = []
for k in C:
    a, s = k.rsplit("-", 1); d = json.loads((H / "evidence" / f"{k}.json").read_text()); D.setdefault(a, {})[int(s)] = d["rings"]; bad += [] if d["ok"] else [k]
rf.D.clear(); rf.D.update(D)
if __name__ == "__main__":
    o = dict(broken=bad, fates={a: {f: sum(x["fate"] == f for R in v.values() for x in R) for f in ("kept", "closed", "joined", "branched", "gone")} for a, v in D.items()})
    R = [(a, s, x, np.array(x["log"])) for a in ("mid", "thin") for s, r in D[a].items() for x in r]; z = [abs(L[:, c["flowA"]].sum() / L[:, c["useA"]].sum()) for *_, L in R if len(L) >= 25]; o["L1"] = dict(rings=len(z), share=float(np.mean(np.array(z) < .02)), median=float(np.median(z)), largest=float(max(z)))
    o["L2"] = rf.comp("mid", "none"); o["L2_thin"] = rf.comp("thin", "none"); w = [(L[25:50, c["through"]], L[50:75, c["through"]]) for *_, L in R if len(L) >= 75]; same = [p.mean() * q.mean() > 0 for p, q in w]; big = [abs(np.r_[p, q].mean()) >= .5 * np.r_[p - p.mean(), q - q.mean()].std() for p, q in w]; n = len(w); k = sum(same); o["L3"] = dict(rings=n, same=k, p=sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n if n else None, big=float(np.mean(big)) if n else None)
    T = [(x["beats"][1]["C2"], abs(L[25:50, c["through"]].mean()) / L[25:50, c["speed"]].mean(), L[25:50, 1].mean(), s + (1e6 if a == "thin" else 0), x["beats"][1]["turns"]) for a, s, x, L in R if len(x["beats"]) > 1]; T = np.array(T)
    if len(T) > 5: u = partial(-T[:, 0], T[:, 1], T[:, 2], T[:, 3]); o["L4"] = dict(rings=len(T), rho=-u["rho"], p=u["p"], C2_range=[float(T[:, 0].min()), float(T[:, 0].max())], turning=int((T[:, 4] != 0).sum()), turning_flow=T[T[:, 4] != 0, 1].tolist(), still_flow_median=float(np.median(T[T[:, 4] == 0, 1])))
    V = np.array([(swing(L[:25, 0]), L[:25, c["useA"]].sum() / L[:25, 0].sum(), L[:25, c["flowA"]].sum() / L[:25, 0].sum(), L[:25, c["useB"]].sum() / L[:25, 0].sum()) for *_, L in R if len(L) >= 25]); hi = V[:, 0] > np.median(V[:, 0]); o["L5"] = dict(rings=len(V), extra_A_used=float(V[hi, 1].mean() - V[~hi, 1].mean()), extra_A_by_flow=float(V[hi, 2].mean() - V[~hi, 2].mean()), extra_B_used=float(V[hi, 3].mean() - V[~hi, 3].mean()), A_used=float(V[:, 1].mean()), swing_halves=[float(V[~hi, 0].mean()), float(V[hi, 0].mean())])
    K = {a: v["kept"] / max(sum(v.values()), 1) for a, v in o["fates"].items()}; o["L6"] = dict(kept=K, diff=K["thick"] - K["none"])
    for k, x in o.items(): print(k, x)
    (H / "result.json").write_text(json.dumps(o, indent=1, default=float))
