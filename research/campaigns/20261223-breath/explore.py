"""explore.py : NOT REGISTERED, written after readout.py was read. -> explore.json
The same soap noise gave other rings when the chemistry's noise was changed, so 'same ring' could not be compared (3 rings only). Here: rings of one box against each other."""
import json
from pathlib import Path
import numpy as np
from readout import breath_ok, med
H = Path(__file__).resolve().parent; C = json.loads((H / "PLAN.json").read_text())["cases"]; g = np.random.default_rng(0)
def rows(pre, kind):
    o = []
    for k, c in C.items():
        if k.startswith(pre):
            for x in json.loads((H / "evidence" / f"{k}.json").read_text())["tracks"]:
                if x["turning"] and x["t0"] <= 100 and x["t0"] + x["life"] >= 400 and x["kind"] == kind and (kind == 0 or x["plain"] > .5 * len(x["y"])): o.append(dict(x["turning"], run=k, seed=c["seed"], b=x["beat"], K=x["K"], phase=x["phase"], t0=x["t0"]))
    return o
def within(c, w, run, N=5000):
    dm = lambda v: v - np.array([v[run == r].mean() for r in run]); a, b = dm(c), dm(w); r = lambda a: float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum())); r0 = r(a); I = [np.where(run == q)[0] for q in set(run)]; n = 0
    for _ in range(N):
        p = a.copy()
        for i in I: p[i] = a[g.permutation(i)]
        n += r(p) >= r0
    return round(r0, 3), (1 + n) / (N + 1), round(float((a * b).sum() / (a * a).sum()), 2)
def order(Q, N=5000):
    """do different pieces of one run point the same way at t=400? compared with pieces drawn from other runs"""
    z = np.exp(1j * np.array([x["phase"][-1] for x in Q])); run = np.array([x["run"] for x in Q]); I = [i for q in sorted(set(run)) if len(i := np.where(run == q)[0]) > 1]; R = lambda z: float(np.mean([abs(z[i].mean()) for i in I])); null = [R(g.permutation(z)) for _ in range(N)]; return dict(runs=len(I), R=round(R(z), 3), chance=round(float(np.mean(null)), 3), p=(1 + sum(n >= R(z) for n in null)) / (N + 1))
if __name__ == "__main__":
    out = {}
    for pre in ("main", "nopush", "fine"):
        for kind in (1, 0):
            Q = rows(pre, kind); c, s, pl = (np.array([x[k] for x in Q], float) for k in ("C", "swing", "places")); run = np.array([x["run"] for x in Q]); seed = np.array([x["seed"] for x in Q]); r, p, _ = within(c, np.log(s), run); lr, _, sl = within(np.log(c), np.log(s), run); o = dict(n=len(Q), r_C_logswing=r, p=p, slope_loglog=sl, r_loglog=lr, r_with_places=within(np.log(pl), np.log(s), run)[0], per_box=[round(float(np.corrcoef(c[seed == q], np.log(s[seed == q]))[0, 1]), 2) for q in sorted(set(seed))])
            E, L = np.array([np.mean(x["K"][:11]) for x in Q]), np.array([np.mean(x["K"][-11:]) for x in Q]); o["K_first_last"] = [med(E), med(L)]; o["K_rose"] = int((L > E).sum()); o["pieces_agree"] = order(Q)
            if kind: tw = np.array([bool(x["turns"]) for x in Q]); o["turned"] = dict(n=int(tw.sum()), swing=med(s[tw]), breathing=sum(breath_ok(x) for x in Q if x["turns"])); o["straight"] = dict(n=int((~tw).sum()), swing=med(s[~tw]), breathing=sum(breath_ok(x) for x in Q if not x["turns"])); o["thirds"] = [[med(c[i]), med(s[i])] for i in np.array_split(np.argsort(c), 3)]
            out[f"{pre}-{'ring' if kind else 'ball'}"] = o; print(pre, kind, o)
    (H / "explore.json").write_text(json.dumps(out, indent=1))
