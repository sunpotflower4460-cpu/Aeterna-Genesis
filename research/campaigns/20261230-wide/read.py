"""read.py : the lines of PLAN.json -> result.json"""
import json
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; D = {f.stem: json.loads(f.read_text()) for f in sorted((H / "evidence").glob("*.json"))}; G = lambda g: {k: o for k, o in D.items() if k.startswith(g + "-")}; R = {}
long_ = lambda o: [r for r in o["rings"] if len(r["L"]) >= 600 and np.median(r["round"]) >= .5]
def sh(o, r): return dict(born=r["t0"], lived=len(r["L"]), first=r["L"][0], least=min(r["L"]), most=max(r["L"]), last=r["L"][-1], round=round(float(np.median(r["round"])), 2), extent=[round(float(v) / o["params"]["n"], 2) for v in np.percentile(r["ext"], (5, 50, 95))], free=int(sum(e <= o["params"]["n"] / 2 for e in r["ext"])), taiji=[round(float(np.mean(v)), 2) for v in np.array_split(r["ok"], 5)], end=r["end"])
for g in ("wide", "narrow", "twin"):
    X = G(g); Z = {k: [sh(o, r) for r in long_(o)] for k, o in X.items()}; R[g] = Z; n = sum(map(len, Z.values())); v = sum((o["params"]["n"] / 128) ** 3 for o in X.values()); print(g, "boxes", len(X), "with a LONG ring", sum(map(bool, Z.values())), "LONG rings", n, "per 128^3", round(n / v, 2) if v else None)
    for k, z in Z.items(): print("  ", k, "longest life", max((len(r["L"]) for r in X[k]["rings"]), default=0), *z, sep=" | ")
w = sum(any(z["free"] >= 600 for z in v) for v in R["wide"].values()); t = sum(map(bool, R["twin"].values())); print("W1", w, "of", len(R["wide"]), "->", "a ring can stay without filling the box" if w >= 2 else "not seen without the box" if w == 0 else "not decided"); print("W3", t, "of", len(R["twin"]), "->", "the start decides" if t >= 7 or t <= 1 else "the smallest differences decide")
q = []
for k, o in D.items():
    for r in long_(o):
        a = np.array([r["ok"], r["out"], r["over"], r["half"]]); hi, lo = a[0] >= .7, a[0] <= .4
        if hi.sum() >= 10 and lo.sum() >= 10: f = lambda m: a[2, m] / np.maximum(abs(a[1, m]), .01); q.append((k, *(round(float(v), 3) for v in (np.median(f(hi)), np.median(f(lo)), np.median(abs(a[1, hi])), np.median(abs(a[1, lo])), np.median(a[2, hi]), np.median(a[2, lo]), a[3, hi].mean(), a[3, lo].mean()))))
s = np.mean([x[2] > x[1] for x in q]) if q else None; print("W4 rings", len(q), "share", s, "->", "not decided" if len(q) < 3 or .3 < s < .7 else "waves of others go with the fading" if s >= .7 else "not so"); print("   box, over/out high, low taiji; out high, low; over high, low; half high, low"); [print("  ", x) for x in q]
R["W"] = dict(W1=w, W3=t, W4=q); (H / "result.json").write_text(json.dumps(R, indent=1, default=lambda v: v.item()))
