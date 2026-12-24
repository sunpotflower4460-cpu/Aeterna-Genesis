"""read.py : registered reading of PLAN.json -> result.json"""
import json
from math import comb
import numpy as np
from scipy.stats import rankdata
from pathlib import Path
H = Path(__file__).resolve().parent; C = json.loads((H / "PLAN.json").read_text())["cases"]; D = {}; g = np.random.default_rng(0)
for k in C: a, s = k.rsplit("-", 1); D.setdefault(a, {})[int(s)] = json.loads((H / "evidence" / f"{k}.json").read_text())["rings"]
def swing(y):
    n = len(y); t = np.arange(n); w = np.hanning(n); F = abs(np.fft.rfft((y - np.polyval(np.polyfit(t, y, 1), t)) * w, 8 * n)); fr = np.fft.rfftfreq(8 * n, 4); return float(2 * F[(fr > 1 / 80) & (fr < 1 / 16)].max() / w.sum() / y.mean())
def comp(a, b, N=20000):
    S = sorted(D[a]); c = lambda R: (sum(x["fate"] == "kept" for x in R), len(R)); A, B = (np.array([c(D[q][s]) for s in S]) for q in (a, b)); f = lambda A, B: A[:, 0].sum() / max(A[:, 1].sum(), 1) - B[:, 0].sum() / max(B[:, 1].sum(), 1); d = f(A, B); n = 0
    for _ in range(N): w = g.random(len(S))[:, None] < .5; n += f(np.where(w, B, A), np.where(w, A, B)) >= d - 1e-12
    return dict(a=A.sum(0).tolist(), b=B.sum(0).tolist(), diff=float(d), p=(1 + n) / (N + 1))
def partial(x, y, z, box, N=20000):
    R = lambda v: rankdata(v) - (len(v) + 1) / 2
    def f(x): a, b, c = R(x), R(y), R(z); a = a - c * (a @ c) / (c @ c); b = b - c * (b @ c) / (c @ c); return float(a @ b / np.sqrt((a @ a) * (b @ b)))
    r = f(x); n = 0
    for _ in range(N):
        p = x.copy()
        for q in set(box): i = np.where(box == q)[0]; p[i] = x[g.permutation(i)]
        n += f(p) >= r - 1e-12
    return dict(rings=len(x), rho=r, p=(1 + n) / (N + 1))
if __name__ == "__main__":
    o = dict(fates={a: {f: sum(x["fate"] == f for R in v.values() for x in R) for f in ("kept", "closed", "joined", "branched", "gone")} for a, v in D.items() if not a.startswith("birth")}); o["F1"] = {a: v["kept"] / max(sum(v.values()), 1) for a, v in o["fates"].items()}
    K = [swing(np.array(x["log"])[25:, 0]) for R in D["frag-0.01"].values() for x in R if x["fate"] == "kept"]; o["F2"] = dict(**comp("frag-0.01", "frag-20.0"), kept_swing_median=float(np.median(K)) if K else None)
    def rows(names, a, b): return np.array([(swing(L[a:b, 0]), L[a:b, 3].sum() / L[a:b, 0].sum(), L[a:b, 1].mean(), x["t"], s + 1e6 * i) for i, q in enumerate(names) for s, R in D[q].items() for x in R for L in [np.array(x["log"])] if len(L) >= b])
    z = rows(["firm-0.1"], 25, 75); o["F3"] = partial(z[:, 0], z[:, 1], z[:, 2], z[:, 4]); o["F3"]["swing_quartiles"] = np.percentile(z[:, 0], [0, 25, 50, 75, 100]).tolist(); o["F3"]["food_quartiles"] = np.percentile(z[:, 1], [0, 25, 50, 75, 100]).tolist()
    z = rows(["frag-0.1", "frag-0.03"], 0, 15); o["F4"] = partial(z[:, 1], z[:, 3], z[:, 2], z[:, 4])
    P = [float(np.linalg.norm((L[:, 9:12] - L[:, 15:18]).mean(0))) for a, v in D.items() if not a.startswith("birth") for R in v.values() for x in R for L in [np.array(x["log"])] if len(L)]; o["F5"] = dict(rings=len(P), share=float(np.mean(np.array(P) < .5)), median=float(np.median(P)), largest=max(P))
    o["F6"] = {q: [float(np.mean([m < 0 for m in M])), float(np.median(M)), len(M)] for q in ("frag-20.0", "frag-0.03") for M in [[float((L[:, 6] - L[:, 2]).mean()) for R in D[q].values() for x in R for L in [np.array(x["log"])] if len(L)]]}
    b, s = ([len(D["birth" + q][k]) for k in sorted(D["birthbeat"])] for q in ("beat", "still")); u = sum(bool(x) and not y for x, y in zip(b, s)); v = sum(bool(y) and not x for x, y in zip(b, s)); o["F7"] = dict(rings=[sum(b), sum(s)], boxes=[sum(map(bool, b)), sum(map(bool, s))], only_beat=u, only_still=v, p=sum(comb(u + v, i) for i in range(u, u + v + 1)) / 2 ** (u + v))
    for k, x in o.items(): print(k, x)
    (H / "result.json").write_text(json.dumps(o, indent=1))
