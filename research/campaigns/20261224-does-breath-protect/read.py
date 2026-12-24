"""read.py : registered reading of PLAN.json -> result.json. Unit = box. Kept = plain ring of t=100 that is still a plain ring at t=400."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
H = Path(__file__).resolve().parent; C = json.loads((H / "PLAN.json").read_text())["cases"]; D = {}; g = np.random.default_rng(0)
for k in C:
    if (p := H / "evidence" / f"{k}.json").exists(): a, s = k.rsplit("-", 1); D.setdefault(a, {})[int(s)] = json.loads(p.read_text())["rings"]
def comp(a, b, N=20000):
    """kept(a) - kept(b), rings pooled; for p the two whites are swapped box by box"""
    S = sorted(set(D[a]) & set(D[b])); cnt = lambda R: (sum(x["fate"] == "kept" for x in R), len(R)); A, B = np.array([cnt(D[a][s]) for s in S]), np.array([cnt(D[b][s]) for s in S]); f = lambda A, B: A[:, 0].sum() / max(A[:, 1].sum(), 1) - B[:, 0].sum() / max(B[:, 1].sum(), 1); d = f(A, B); n = 0
    for _ in range(N): w = g.random(len(S)) < .5; n += f(np.where(w[:, None], B, A), np.where(w[:, None], A, B)) >= d - 1e-12
    return dict(kept_a=A.sum(0).tolist(), kept_b=B.sum(0).tolist(), diff=round(float(d), 3), p=(1 + n) / (N + 1), boxes=len(S))
def swing(M): M = np.array(M[:23]); t = np.arange(len(M)) * 4.; h = np.hanning(len(M)); return float(2 * abs((np.exp(-2j * np.pi * t / 44) * h / h.sum()) @ (M - np.polyval(np.polyfit(t, M, 1), t))) / M.mean())
if __name__ == "__main__":
    o = dict(fates={a: {f: sum(x["fate"] == f for R in v.values() for x in R) for f in ("kept", "closed", "joined", "branched", "gone")} for a, v in D.items()}, P1=comp("still", "beat"), P2=comp("steady", "beat"), P3=comp("still", "steady"), P4=comp("fullbeat", "fullstill"))
    R = [(swing(x["M"]), x["t"], s) for s, v in D["beat"].items() for x in v if len(x["M"]) >= 23]; y, t = np.array([r[0] for r in R]), np.array([r[1] for r in R]); rho = lambda y: float(np.corrcoef(rankdata(y), rankdata(t))[0, 1]); r0 = rho(y); o["P5"] = dict(rings=len(R), rho=round(r0, 3), p=(1 + sum(rho(g.permutation(y)) <= r0 + 1e-12 for _ in range(20000))) / 20001, short=sum(len(x["M"]) < 23 for v in D["beat"].values() for x in v))
    for k, v in o.items(): print(k, v)
    (H / "result.json").write_text(json.dumps(o, indent=1))
