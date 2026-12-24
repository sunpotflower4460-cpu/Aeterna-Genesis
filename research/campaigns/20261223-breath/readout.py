"""readout.py [test] : registered reading of PLAN.json -> result.json"""
import json, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent
def groups(q):
    G = []
    for x in q:
        for g in G:
            if g[0]["seed"] == x["seed"] and np.linalg.norm((np.array(x["at"]) - g[0]["at"] + 24) % 48 - 24) < 4: g.append(x); break
        else: G.append([x])
    return G
def slope(q, N=20000):
    """same ring, other start of the turns: does a ring breathe more when its turns agree more? r of C and log swing after taking off each ring's own mean; shuffled within a ring"""
    G = [g for g in groups(q) if len(g) > 1]
    if not G: return dict(rings=0)
    a = [np.array([x["C"] for x in g]) for g in G]; b = [np.log([x["swing"] for x in g]) for g in G]; a = [x - x.mean() for x in a]; b = [x - x.mean() for x in b]; B = np.concatenate(b); s = lambda z: float((np.concatenate(z) * B).sum() / np.sqrt((np.concatenate(z) ** 2).sum() * (B ** 2).sum())); r = s(a); g = np.random.default_rng(0); null = np.array([s([g.permutation(x) for x in a]) for _ in range(N)])
    return dict(rings=len(G), rows=len(B), boxes=len({x[0]["seed"] for x in G}), r=round(r, 3), p=float((1 + (null >= r - 1e-12).sum()) / (N + 1)))
def turned(q, N=20000):
    G = [g for g in groups(q) if 0 < sum(x["tw"] for x in g) < len(g)]
    if not G: return dict(rings_with_both=0)
    v = [(np.log([x["swing"] for x in g]), np.array([x["tw"] for x in g])) for g in G]; st = lambda ls: float(np.mean([y[l].mean() - y[~l].mean() for (y, _), l in zip(v, ls)])); d = st([t for _, t in v]); g = np.random.default_rng(0); null = np.array([st([g.permutation(t) for _, t in v]) for _ in range(N)])
    return dict(rings_with_both=len(G), boxes=len({x[0]["seed"] for x in G}), ratio=round(float(np.exp(d)), 3), p=float((1 + (null <= d + 1e-12).sum()) / (N + 1)))
def breath_ok(x): return x["swing"] >= .01 and x["b"]["share"] >= .5 and x["b"]["keeps"] >= .7 and x["b"]["turns"] >= 3
med = lambda v: round(float(np.median(v)), 4) if len(v) else None
def summary(q): return dict(n=len(q), breathing=sum(map(breath_ok, q)), old_rule=sum(x["b"]["yes"] for x in q), swing=med([x["swing"] for x in q]), C=med([x["C"] for x in q]), period=med([x["period"] for x in q]))
if __name__ == "__main__":
    if sys.argv[1:] == ["test"]:
        hit = {0.: 0, 1.: 0}
        for e in hit:
            for k in range(20):
                g = np.random.default_rng(k); q = [dict(seed=i, at=[0, 0, 0], C=(c := g.uniform(.2, .8)), tw=c < .5, swing=float(np.exp(g.normal() * .4 + e * 2 * c + s))) for i in range(12) for s in [g.normal()] for _ in range(3)]; hit[e] += slope(q, 1000)["p"] < .05
        print("made-up data, found of 20: no link", hit[0.], "; link", hit[1.]); sys.exit()
    C = json.loads((H / "PLAN.json").read_text())["cases"]; R = {k: json.loads(p.read_text()) for k in C if (p := H / "evidence" / f"{k}.json").exists()}; print("runs", len(R), "of", len(C)); o = {}
    for pre in ("main", "nopush", "fine"):
        T = [dict(x, seed=C[k]["seed"], hseed=C[k]["hseed"], plain_=x["kind"] == 1 and x["plain"] > .5 * len(x["y"])) for k, r in R.items() if k.startswith(pre) for x in r["tracks"]]; full = lambda t: [dict(x["turning"], seed=x["seed"], at=x["at"], b=x["beat"], tw=bool(x["turning"]["turns"])) for x in t if x["turning"] and x["t0"] <= 100 and x["t0"] + x["life"] >= 400]
        early = [x for x in T if x["plain_"] and x["t0"] <= 100]; D = full([x for x in T if x["plain_"]]); B = full([x for x in T if x["kind"] == 0]); K = {}
        for s in sorted({x["seed"] for x in D}): a, b = [x["period"] for x in D if x["seed"] == s], [x["period"] for x in B if x["seed"] == s]; K[s] = (med(a), med(b))
        o[pre] = dict(donuts_early=len(early), still_there=len([x for x in early if x["t0"] + x["life"] >= 400]), donuts=summary(D), balls=summary(B), swing_with_C=slope(D), turned=turned(D), period_ring_ball_by_box=K); print(pre); [print("  ", k, v) for k, v in o[pre].items()]
    o["plain"] = {k: r["field"] for k, r in R.items() if k.startswith("plain")}; print(*o["plain"].items(), sep="\n"); (H / "result.json").write_text(json.dumps(o, indent=1))
