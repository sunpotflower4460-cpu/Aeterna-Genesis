"""old.py : in the 28 records of 20261230-wide, when does a ring stop sending waves? (a first look, before any line is set)"""
import json, sys, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; W = H.parent / "20261230-wide"
def runs(m, n):   # stretches of True of at least n
    e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])); return [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a >= n]
def events(o, n=8, hi=.3, lo=.12):
    for r in o["rings"]:
        w = np.abs(np.array(r["out"], float))
        if len(w) < 2 * n: continue
        H_, L_ = runs(w >= hi, n), runs(w <= lo, n)
        for a, b in H_:
            z = [x for x in L_ if x[0] >= b]
            if z: c = z[0][0]; yield "stops", r, b, c
        for a, b in L_:
            z = [x for x in H_ if x[0] >= b]
            if z: yield "starts", r, b, z[0][0]
if __name__ == "__main__":
    N = dict(sender=0, silent=0, mixed=0); how = {}
    for f in sorted((W / "evidence").glob("*.json")):
        o = json.loads(f.read_text())
        for r in o["rings"]:
            w = np.abs(np.array(r["out"], float))
            if len(w) < 20: continue
            k = "sender" if np.mean(w >= .3) > .7 else "silent" if np.mean(w <= .12) > .7 else "mixed"; N[k] += 1; how.setdefault(k, []).append((r["how"], r["t0"], len(r["L"]), np.median(r["L"]), r["end"]))
        for k, r, b, c in events(o):
            q = lambda key, i: round(float(np.mean(r[key][max(i - 3, 0):i + 1])), 2); print(f.stem, k, "born", r["t0"], "from t", r["t0"] + 5 * b, "to", r["t0"] + 5 * c, "| length", r["L"][5 * b - 5], r["L"][min(5 * c, len(r["L"]) - 1)], "| over before, after", q("over", b), q("over", c), "| out", [round(float(x), 2) for x in np.abs(r["out"])[max(b - 6, 0):c + 3]][:22])
    print(N)
    for k, v in how.items(): print(k, "median born %.0f lived %.0f length %.0f" % tuple(np.median([x[1:4] for x in v], 0)), {h: sum(x[0] == h for x in v) for h in sorted({x[0] for x in v})}, {h: sum(x[4] == h for x in v) for h in sorted({x[4] for x in v})})
