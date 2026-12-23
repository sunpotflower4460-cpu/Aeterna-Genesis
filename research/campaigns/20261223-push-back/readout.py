"""readout.py : registered reading -> result.json.  Class of a ring = turns at t=140 (one hole, no branch, >= 95 % of loops agree). Fate = its hole at the end."""
import json
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; C = json.loads((H / "PLAN.json").read_text())["cases"]; R = {k: json.loads((H / "evidence" / f"{k}.json").read_text()) for k in C if (H / "evidence" / f"{k}.json").exists()}; print("runs", len(R), "of", len(C)); o = {}
def rows(pre):
    for k, r in R.items():
        if not k.startswith(pre): continue
        n = C[k].get("n", 48)
        for L in r["rings"]:
            g = {x[0]: x for x in L["log"]}; a = g.get(140)
            if a and a[7] and a[3] >= .95: z = L["log"][-1]; yield dict(seed=C[k]["seed"], hseed=C[k]["hseed"], tw=a[2] > 0, at=np.array(a[8]) * 48 / n, end=L["end"], t_end=L["t_end"], R0=a[5], r0=a[6], R1=z[5], r1=z[6], tw_end=bool(z[2]) if z[3] >= .95 else None, slipped=any(x[3] >= .95 and (x[2] > 0) != (a[2] > 0) for x in L["log"] if x[0] > 140))
def tally(q): e = [x["end"] for x in q]; op = [x for x in q if x["end"] is None]; return dict(rings=len(q), open=len(op), closed=e.count("hole closed"), merged=e.count("merged"), other=len(q) - len(op) - e.count("hole closed") - e.count("merged"), changed_turns=sum(x["slipped"] for x in q), R140=round(float(np.mean([x["R0"] for x in q])), 3) if q else None, R_end=round(float(np.mean([x["R1"] for x in op])), 3) if op else None, tube_end=round(float(np.mean([x["r1"] for x in op])), 3) if op else None)
def paired(q, f, seed=0):
    q = [x for x in q if f(x) is not None]; groups = []
    for x in q:
        for g in groups:
            if g[0]["seed"] == x["seed"] and np.linalg.norm((x["at"] - g[0]["at"] + 24) % 48 - 24) < 4: g.append(x); break
        else: groups.append([x])
    groups = [g for g in groups if 0 < sum(x["tw"] for x in g) < len(g)]
    if not groups: return dict(rings_with_both=0)
    v = [(np.array([float(f(x)) for x in g]), np.array([x["tw"] for x in g])) for g in groups]; st = lambda ls: float(np.mean([y[l].mean() - y[~l].mean() for (y, _), l in zip(v, ls)])); d = st([t for _, t in v]); rng = np.random.default_rng(seed); null = np.array([st([rng.permutation(t) for _, t in v]) for _ in range(20000)]); return dict(rings_with_both=len(groups), boxes=len({g[0]["seed"] for g in groups}), diff=round(d, 4), p_one_sided=float((1 + (null >= d - 1e-12).sum()) / 20001), p_other_side=float((1 + (null <= d + 1e-12).sum()) / 20001))
alive = lambda x: None if x["end"] in ("merged", "other", "gone") else x["end"] is None
for pre in ("push", "zero", "fine"):
    q = list(rows(pre)); o[pre] = dict(twisted=tally([x for x in q if x["tw"]]), untwisted=tally([x for x in q if not x["tw"]]), hole_same_ring=paired(q, alive), radius140_same_ring=paired(q, lambda x: x["R0"]), radius_end_same_ring=paired(q, lambda x: x["R1"] if x["end"] is None else None), tube_end_same_ring=paired(q, lambda x: x["r1"] if x["end"] is None else None)); print(pre); [print("  ", k, v) for k, v in o[pre].items()]
json.dump(o, open(H / "result.json", "w"), indent=1)
