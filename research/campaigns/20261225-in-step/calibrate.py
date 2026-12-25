"""calibrate.py : existing records only, to place the lines of the next proposal. (1) wobble of the spacing of each kind of piece; (2) does a small ball's spacing follow WHERE in its beat the very big ball beats?"""
import json, sys
import numpy as np
from step import H, E, rises
def pieces(f):
    r = json.loads(f.read_text()); T = [x for x in r["tracks"] if x["end"] == "kept" and np.ptp(x["soap"]) < .3 * np.mean(x["soap"])]; R = [np.mean(x["soap"]) for x in T if x["kind"] == "ring"]; m = np.mean(R) if R else np.nan; out = []
    for x in T: z = np.mean(x["soap"]); s = rises(x["X"], 400); out.append(("ring" if x["kind"] == "ring" else "small" if z < m / 2 else "big" if z > 1.5 * m else "mid", z, s, np.array(x["at"]) if "at" in x else None))
    return out
def wob(s): d = np.diff(s); k = np.arange(len(d)); return float(np.std(d - np.polyval(np.polyfit(k, d, 1), k)))
def phase(s, g):
    """for each interval of s: phase (0..1) of g's nearest earlier beat at its start"""
    o = []
    for a, b in zip(s, s[1:]):
        i = np.searchsorted(g, a) - 1
        o.append((a - g[i]) / (g[i + 1] - g[i]) if 0 <= i < len(g) - 1 else np.nan)
    return np.array(o)
if __name__ == "__main__":
    F = [H / "evidence" / f"{w}-{s}.json" for w in ("plain", "nopush") for s in (225716, 225717)] + [E / "evidence" / "long-flow-225701.json"] + [E / "evidence" / f"{f}-{s}.json" for f in ("none", "flow") for s in range(225711, 225716)]; D = {}
    for f in F:
        P = pieces(f); print(f.stem, {k: [round(float(np.median([wob(p[2]) for p in P if p[0] == k])), 2), sum(p[0] == k for p in P)] for k in ("big", "ring", "small") if any(p[0] == k for p in P)}, "big", [(round(p[1]), round(float(np.diff(p[2]).mean()), 1)) for p in P if p[0] == "big"])
        G = [p for p in P if p[0] == "big"]
        if G:
            g = max(G, key=lambda p: p[1])
            for k in ("small", "ring"):
                x = [(phase(p[2], g[2]), np.diff(p[2]) - np.diff(p[2]).mean()) for p in P if p[0] == k]
                if x: a, b = (np.concatenate(q) for q in zip(*x)); ok = ~np.isnan(a); D[f.stem, k] = (a[ok], b[ok]); M = np.c_[np.cos(2 * np.pi * a[ok]), np.sin(2 * np.pi * a[ok]), np.ones(ok.sum())]; c = np.linalg.lstsq(M, b[ok], rcond=None)[0]; print("     ", k, "phase of big ball covers %.2f..%.2f" % (a[ok].min(), a[ok].max()), "pull size %.2f, slowest at phase %.2f, explains %.2f" % (np.hypot(*c[:2]), np.arctan2(c[1], c[0]) / 2 / np.pi % 1, 1 - np.var(b[ok] - M @ c) / np.var(b[ok])))
