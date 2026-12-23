"""doubt.py : NOT registered, written after the result. Tries to break it. -> doubt.json"""
import contextlib, io, itertools, json
from pathlib import Path
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import readout
import waiting
H = Path(__file__).resolve().parent; q = list(readout.rows("push")); o = {}; op = lambda x: float(x["end"] is None)
def by_ring(q): return [(g[0]["seed"], np.mean([op(x) for x in g if x["tw"]]) - np.mean([op(x) for x in g if not x["tw"]])) for g in waiting.groups([x for x in q if x["end"] in (None, "hole closed")])]
def by_box(q):
    r = by_ring(q); b = np.array([np.mean([d for s, d in r if s == k]) for k in sorted({s for s, _ in r})]); n = np.array([(b * np.array(s)).mean() for s in itertools.product((1, -1), repeat=len(b))]); return dict(rings=len(r), boxes=len(b), diff=round(float(b.mean()), 3), per_box=b.round(2).tolist(), p_one_sided=float((n >= b.mean() - 1e-12).mean()))
o["one number per box, signs flipped"] = by_box(q)
for t in (180, 200): o[f"without rings that closed by {t}"] = by_box([x for x in q if x["end"] is None or x["t_end"] > t])
# size at t=140: does it explain it?
g = [x for k in waiting.groups(q) for x in k if x["end"] in (None, "hole closed")]; G = waiting.groups(q); X = []; Y = []
for k in G:
    k = [x for x in k if x["end"] in (None, "hole closed")]; m = np.array([[x["tw"], x["R0"], x["r0"]] for x in k], float); y = np.array([op(x) for x in k]); X.append(m - m.mean(0)); Y.append(y - y.mean())
o["same ring, twist and size together (least squares: twist, big radius, tube)"] = np.linalg.lstsq(np.concatenate(X), np.concatenate(Y), rcond=None)[0].round(3).tolist(); o["twist alone"] = round(float(np.linalg.lstsq(np.concatenate(X)[:, :1], np.concatenate(Y), rcond=None)[0][0]), 3)
o["kind fixed at another time"] = {}
for t in (120, 160, 180):
    r = []
    for k, R in readout.R.items():
        if k.startswith("push"):
            for L in R["rings"]:
                a = {x[0]: x for x in L["log"]}.get(t)
                if a and a[7] and a[3] >= .95: r.append(dict(seed=R["params"]["seed"], tw=a[2] > 0, at=np.array(a[8]), end=L["end"], t_end=L["t_end"]))
    o["kind fixed at another time"][t] = by_box(r) | dict(twisted=[sum(op(x) for x in r if x["tw"]), sum(x["tw"] for x in r)], untwisted=[sum(op(x) for x in r if not x["tw"]), sum(not x["tw"] for x in r)])
o["twisted at 140: turn kept / turn changed -> open, closed"] = {s: [sum(x["end"] is None for x in q if x["tw"] and x["slipped"] == f), sum(x["end"] == "hole closed" for x in q if x["tw"] and x["slipped"] == f)] for s, f in (("kept", False), ("changed", True))}
last = []
for k, R in readout.R.items():
    if k.startswith("push"):
        for L in R["rings"]:
            if L["end"] == "hole closed": z = L["log"][-1]; last.append((z[0], z[2] if z[3] >= .95 else "unclear"))
o["turns in the last frame before closing"] = {str(v): sum(x[1] == v for x in last) for v in {x[1] for x in last}}
json.dump(o, open(H / "doubt.json", "w"), indent=1); [print(k, v) for k, v in o.items()]
cand = [(k["seed"], k["hseed"], j["hseed"], k["R0"], j["R0"], k["at"].tolist()) for g in G for k in g for j in g if k["tw"] and not j["tw"] and k["end"] is None and not k["slipped"] and j["end"] == "hole closed" and k["tw_end"]]; print(len(cand)); [print(x) for x in cand[:12]]
