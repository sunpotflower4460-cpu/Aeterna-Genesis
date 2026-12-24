"""read.py : registered reading of PLAN.json -> result.json (same functions as 20261223-breath/readout.py)"""
import json, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "20261223-breath"))
from readout import groups, slope, turned, summary, breath_ok
C = json.loads((H / "PLAN.json").read_text())["cases"]; out = {}
for pre in ("main", "fine"):
    D, early = [], 0
    for k, c in C.items():
        if not k.startswith(pre) or not (p := H / "evidence" / f"{k}.json").exists(): continue
        for x in json.loads(p.read_text())["tracks"]:
            if x["kind"] != 1 or x["plain"] <= .5 * len(x["y"]) or x["t0"] > 100: continue
            early += 1
            if x["turning"] and x["t0"] + x["life"] >= 400: D.append(dict(x["turning"], seed=c["seed"], at=x["at"], b=x["beat"], tw=bool(x["turning"]["turns"])))
    G = [g for g in groups(D) if len(g) > 1]; q = lambda k: np.concatenate([np.log([x[k] for x in g]) - np.mean(np.log([x[k] for x in g])) for g in G]) if G else np.zeros(1); a, w = q("C"), q("swing"); bx = {}
    for g in G: c = np.array([x["C"] for x in g]); v = np.log([x["swing"] for x in g]); bx[g[0]["seed"]] = bx.get(g[0]["seed"], 0) + float((c - c.mean()) @ (v - v.mean()))
    out[pre] = dict(donuts_early=early, still_there=len(D), donuts=summary(D), same_ring=slope(D), slope_loglog=round(float(a @ w / max(a @ a, 1e-12)), 2), boxes_positive=[sum(v > 0 for v in bx.values()), len(bx)], turned=turned(D), C_spread=round(float(np.concatenate([[x["C"] - np.mean([y["C"] for y in g]) for x in g] for g in G]).std()), 3) if G else None); print(pre, *out[pre].items(), sep="\n   ")
(H / "result.json").write_text(json.dumps(out, indent=1))
