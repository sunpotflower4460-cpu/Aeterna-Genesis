"""hole_check.py : registered reading of PLAN_hole.json (after `budget.py more`) -> hole_check.json"""
import json
import numpy as np
from scipy.stats import rankdata
from budget import *
from pilotr import tori, donut
import pilot3
R = []; N = 88; t = np.arange(N); e = np.exp(-2j * np.pi * t * 2 / N)
for s in (225103, 225104, 225102):
    for b in (-.2, -.1):
        z = np.load(f"{DIR}/full-b{abs(b)}-{s}.npz"); P = {**LAW, "b": b, "chi": 1.5 * b}; u, X, Y = [z[q].astype(float)[:N] for q in "uXY"]; L = []
        for q in tori.shape.report(u[-1] > 0, 20):
            m = q["mask"]
            if int(q["handles"]) == 1 and not tori.wraps(m) and donut.ends(m) == 1: L.append(m)
        J = [[] for _ in L]; geo = []
        for m in L:
            at = np.angle(np.exp(2j * np.pi * np.argwhere(m) / 48).mean(0)) * 48 / 2 / np.pi; vm = (np.argwhere(m) - at + 24) % 48 - 24; ax = np.linalg.svd(vm - vm.mean(0), full_matrices=False)[2]; v = (np.indices((n,) * 3).reshape(3, -1).T - at + 24) % 48 - 24; c = v @ ax.T; geo.append((at, ax, (np.hypot(c[:, 0], c[:, 1]) < 2) & (abs(c[:, 2]) < 2)))
        for a in range(0, N, 2):
            _, _, _, _, _, _, mu = terms(u[a], X[a], Y[a], P); G = rfftn(mu - b * X[a]) * (K2 < 9); j = np.array([-bt(d * G) for d in NY]).reshape(3, -1)
            for i, (_, ax, hole) in enumerate(geo): J[i].append(ax @ j[:, hole].mean(1))
        for m, (at, ax, hole), j in zip(L, geo, J):
            j = np.array(j); mm = m & (u.min(0) > 0); x = e @ (X[:, mm] - X[:, mm].mean(0)); C2 = float(abs(x.sum()) / abs(x).sum()); f = np.zeros(m.shape, complex); f[mm] = x; tw = pilot3.push.ring.twist(m, f)[0]; R.append(dict(seed=s, b=b, at=at.round(1).tolist(), C2=C2, turns=tw, across=float(np.sqrt((j[:, :2] ** 2).sum(1).mean())), along=float(np.sqrt((j[:, 2] ** 2).mean())))); print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in R[-1].items()}, flush=True)
g = np.array([f"{x['seed']}{x['b']}" for x in R]); c = np.array([x["C2"] for x in R]); y = np.array([x["across"] / abs(x["b"]) for x in R]); rho = lambda c: float(np.corrcoef(rankdata(c), rankdata(y))[0, 1]); r0 = rho(c); rg = np.random.default_rng(0); nul = []
for _ in range(20000):
    p = c.copy()
    for k in set(g): i = np.where(g == k)[0]; p[i] = c[rg.permutation(i)]
    nul.append(rho(p) <= r0 + 1e-12)
tw = np.array([bool(x["turns"]) for x in R]); o = dict(rings=len(R), H1_rho=r0, H1_p=(1 + sum(nul)) / 20001, H2=float(np.mean([x["across"] > x["along"] for x in R])), H3_ratio=float(np.median(y[tw]) / np.median(y[~tw & (c > .7)])) if tw.any() and (~tw & (c > .7)).any() else None, n_twisted=int(tw.sum()), n_together=int((~tw & (c > .7)).sum())); print(o); (H / "hole_check.json").write_text(json.dumps(dict(read=o, rings=R), indent=1))
