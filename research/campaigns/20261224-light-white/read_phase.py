"""read_phase.py : registered reading of PLAN_phase.json -> result_phase.json"""
import json
from pathlib import Path
import numpy as np
from scipy.stats import rankdata, spearmanr
H = Path(__file__).resolve().parent; D = {}; rng = np.random.default_rng(1)
for k in json.loads((H / "PLAN_phase.json").read_text())["cases"]: a, s = k.rsplit("-", 1); D.setdefault(a, []).append(json.loads((H / "evidence_phase" / f"{k}.json").read_text()))
R = {a: [np.array(d["rec"]) for d in v] for a, v in D.items()}; o = {}; LIT = ["p-g3.1-d0.3", "p-g3.5-d0.3", "p-g5.0-d0.3"]
l = lambda d, q: [x for x in d["rings"] if x["kind"] == q]
def within(x, y, g, side, N=20000):
    x, y = map(np.asarray, (x, y)); g = np.asarray(g); r = spearmanr(x, y)[0]; J = [np.where(g == u)[0] for u in np.unique(g)]; rx, ry = rankdata(x), rankdata(y); rx = rx - rx.mean(); ry = ry - ry.mean(); s = rx @ ry; c = 0
    for _ in range(N):
        z = ry.copy()
        for j in J: z[j] = ry[rng.permutation(j)]
        c += side * (rx @ z) >= side * s - 1e-9
    return dict(rho=round(float(r), 3), p=(c + 1) / (N + 1), n=len(x))
for a in D:
    e = [r[-1] for r in R[a]]; o[a] = dict(boxes=len(e), lit=sum(x[1] > 1 for x in e), lit_at=[next((float(z[0]) for z in r if z[1] > 1), None) for r in R[a]], K_end=[float(x[2]) for x in e], reach_end=[float(x[3]) for x in e], line_end=[float(x[4]) for x in e])
    for q in ("line", "light"): L = [x for d in D[a] for x in l(d, q)]; v = [x["life"] for x in L]; o[a][q] = dict(boxes_with=sum(bool(l(d, q)) for d in D[a]), born=len(v), median_life=float(np.median(v)) if v else None, life40=sum(x >= 40 for x in v), life200=sum(x >= 200 for x in v), longest=[max([x["life"] for x in l(d, q)], default=0) for d in D[a]], ends={e_: sum(x["end"] == e_ for x in L) for e_ in ("gone", "closed up", "joined", "branched", "alive")})
E = [(a, r, d) for a in LIT for r, d in zip(R[a], D[a])]
o["F1"] = dict(dark_lit=sum(o[a]["lit"] for a in ("p-g2.8-d0.3", "p-g2.95-d0.3")), above_lit=sum(o[a]["lit"] for a in LIT)); o["F2"] = dict(K_below_9=sum(r[-1, 2] < .9 for _, r, _ in E), K_median=float(np.median([r[-1, 2] for _, r, _ in E])), reach_median=float(np.median([r[-1, 3] for _, r, _ in E])))
o["F3"] = dict(boxes=sum(bool(l(d, "line")) for *_, d in E), live200=sum(x["life"] >= 200 for *_, d in E for x in l(d, "line"))); o["F4"] = dict(boxes_without=sum(all(x["life"] < 40 for x in l(d, "light")) for *_, d in E))
def two(f, side):
    a, b = ([f(d) for d in D[k]] for k in ("p-g3.5-d0.06", "p-g3.5-d0.3")); z = np.array(a + b, float); s = side * (np.mean(a) - np.mean(b)); c = 0
    for _ in range(20000): q = rng.permutation(z); c += side * (q[:8].mean() - q[8:].mean()) >= s - 1e-9
    return dict(d06=a, d3=b, p=(c + 1) / 20001)
o["F5"] = dict(born=two(lambda d: len(l(d, "line")), 1), longest=two(lambda d: max([x["life"] for x in l(d, "line")], default=0), -1))
o["F6"] = within([r[r[:, 0] >= 200, 2].mean() for _, r, _ in E], [sum(x["t0"] >= 200 for x in l(d, "line")) for *_, d in E], [a for a, *_ in E], -1)
x, y, g, al = [], [], [], 0
for i, (_, r, d) in enumerate(E):
    for q in l(d, "line"):
        if q["end"] == "alive": al += 1
        else: x.append(r[int(q["t0"]) // 4, 3]); y.append(q["life"]); g.append(i)
o["F7"] = {**within(x, y, g, 1), "alive_left_out": al}
for k, v in o.items(): print(k, v)
(H / "result_phase.json").write_text(json.dumps(o, indent=1, default=int))
