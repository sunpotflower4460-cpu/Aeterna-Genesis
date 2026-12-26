"""read.py : the lines of PLAN.json -> result.json"""
import json, sys
import numpy as np
from scipy.signal import find_peaks
from pathlib import Path
from phase import H, peaks
from holes import life
def dip(x):
    X, c = np.array(x["X"], float), np.array(x["soap"], float); n = min(len(X), len(c), 101); X, c = X[:n], c[:n]
    if n < 20: return None
    k = [i for i in find_peaks(X, prominence=.1 * X.mean())[0] if i >= 7]; return float(np.median([c[i] / c[i - 7] - 1 for i in k])) if k else None
def look(r):
    b, T = r["box"], r["params"]["T"]; R = r["follow"]; s = lambda k, i, j: float(np.sum(b[k][i:j])); D = [d for d in map(dip, R) if d is not None]; k, sw = peaks(r); E = [life(x, T) for x in R]; near = lambda t: int(t - k[abs(k - t).argmin()]) if len(k) else None
    return dict(ok=bool(r["ok"]), rings=len(R), ends=[(e, t) for t, e, _ in E], lost_at=float(np.median([t for t, _, _ in E])) if E else None, lost_unjoined=float(np.median([t for t, e, _ in E if e != "joined"])) if any(e != "joined" for _, e, _ in E) else None, first=[(S[0][0], S[0][1], near(S[0][0])) for _, _, S in E if S], shuts=[S for _, _, S in E], swing=sw, dip=float(np.median(D)) if D else None, per_soap=s("useA_in", 51, 101) / s("inside", 51, 101), size200=[x["soap"][0] for x in R if x["soap"]], old_rule=[(x["end"], x["t"]) for x in r["tracks"] if x["kind"] == "ring"])
def lines(o):
    S = sorted({k.rsplit("-", 1)[1] for k in o if k.startswith("full")}); v = lambda g, k: [o[f"{g}-{s}"][k] for s in S]; L = {}
    f = lambda g: [p for q in v(g, "first") for _, _, p in q if p is not None]; early = lambda p: sum(-28 <= x <= 0 for x in p); p = f("full"); L["Q1"] = [bool(len(p) >= 6 and early(p) >= .8 * len(p)), f"{early(p)}/{len(p)}", sorted(p)]
    def later(g, k="lost_at"): e = [x - y for x, y in zip(v(g, k), v("full", k)) if x is not None and y is not None]; return [bool(len(e) >= 5 and sum(d > 0 for d in e) >= len(e) - 1 and np.median(e) >= 100), e]
    L["Q2"], L["Q3"] = later("steady"), later("weak"); a, c = v("full", "dip"), v("steady", "dip"); L["Q4"] = [bool(sum(x is not None and x <= -.03 for x in a) >= 5 and sum(x is not None and y is not None and y - x >= .03 for x, y in zip(a, c)) >= 5), "full", np.round([np.nan if x is None else x for x in a], 3).tolist(), "steady", np.round([np.nan if x is None else x for x in c], 3).tolist()]
    L["told: weak dip"] = [None if x is None else round(x, 3) for x in v("weak", "dip")]; L["told: before the beat"] = {g: (early(f(g)), len(f(g)), sorted(f(g))) for g in ("steady", "weak")}; L["told: joined left out"] = {g: later(g, "lost_unjoined")[1] for g in ("steady", "weak")}; L["told: eaten per soap against full"] = {g: np.round(np.array(v(g, "per_soap")) / v("full", "per_soap"), 3).tolist() for g in ("steady", "weak")}
    L["told: first shuts that open again within 200"] = {g: (sum(n < 200 for q in v(g, "first") for _, n, _ in q), sum(len(q) for q in v(g, "first")), "of rings", sum(v(g, "rings"))) for g in ("full", "steady", "weak")}
    q = [L[k][0] for k in ("Q1", "Q2", "Q3", "Q4")]; L["answer"] = "the push of the beat closes them" if all(q) else "the push shortens life, but how is not settled" if q[1] and q[2] else "cannot be decided"; return L
if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else "evidence"; o = {f.stem: look(json.loads(f.read_text())) for f in sorted((H / d).glob("*.json"))}
    for k, x in o.items(): print(k, json.dumps(x))
    if d == "evidence" and len(o) == len(json.loads((H / "PLAN.json").read_text())["cases"]): L = lines(o); [print(k, x) for k, x in L.items()]; (H / "result.json").write_text(json.dumps(dict(cases=o, lines=L), indent=1))
