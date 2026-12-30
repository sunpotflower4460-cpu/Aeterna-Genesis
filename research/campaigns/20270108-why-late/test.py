"""test.py [DIR] : the registered lines (PLAN.json). delay D = pushed - unpushed at equal 1000/size ; left L = the same at equal A inside (or another thing). One common slope per thing, from rings compared INSIDE their own box only (all whites together); then one number a white."""
import sys, numpy as np
from same import load
def val(x, k): return 1000 / x["vol"] if k == "1/vol" else x[k]
def left(R, k, hi, lo=-.002):
    y, q = np.array([x["spacing"] for _, _, x in R]), np.array([val(x, k) for _, _, x in R]); g = np.array([f"{s} {b}" for s, b, _ in R]); c = lambda z: z - np.array([z[g == a].mean() for a in g]); s = c(q) @ c(y) / (c(q) @ c(q)); r = y - s * q; out = {}
    for w in sorted({a for a, _, _ in R}):
        a, b = g == f"{w} {hi}", g == f"{w} {lo}"
        if a.any() and b.any(): out[w] = r[a].mean() - r[b].mean()
    return s, out
def pairs(R, tol):
    """rings of the same white and different push whose A is equal within tol: no slope needed"""
    P = [(s, x["spacing"] - y["spacing"], abs(x["vol"] / y["vol"] - 1)) for s, b, x in R for t, c, y in R if b < c and s == t and abs(x["A"] - y["A"]) <= tol]; return P
if __name__ == "__main__":
    R = [z for z in load(sys.argv[1] if len(sys.argv) > 1 else "evidence") if z[2]["kind"] == "ring"]; S = sorted({b for _, b, _ in R}); hi = S[0]; med = lambda d: float(np.median(list(d.values())))
    print("rings", len(R), "pushes", S); D = {b: left(R, "1/vol", b)[1] for b in S[:-1]}; W = list(D[hi])
    for b in S[:-1]: print("delay at equal size, push %g:" % b, {w: round(v, 2) for w, v in D[b].items()}, "median %.2f" % med(D[b]))
    _, L = left(R, "A", hi); q = {w: L[w] / D[hi][w] for w in W}; rows = {}
    print("E1 MAIN left at equal food A:", {w: round(v, 2) for w, v in L.items()}, "| fraction left", {w: round(v, 2) for w, v in q.items()}, "median %.2f" % med(q))
    ok = [w for w in W if D[hi][w] >= .6]; n = sum(q[w] <= .5 for w in ok); m = np.median([q[w] for w in ok]) if ok else np.nan
    print("   counted", len(ok), "->", "not decided (too few)" if len(ok) < 7 else "FOOD IS MOST OF IT" if n >= len(ok) - 1 and m <= .35 else "FOOD IS NOT IT" if m >= .65 else "partly / not decided")
    for k in ("A", "vol", "thick", "hole", "pace", "peak", "edge", "X", "Y", "B", "work"): s, l = left(R, k, hi); rows[k] = np.median([abs(l[w]) / D[hi][w] for w in ok] or [np.nan]); print("E2 equal %-6s slope %8.3f |fraction left| median %.2f" % (k, s, rows[k]))
    print("   A leaves least:", min(rows, key=rows.get) == "A")
    A = {b: {w: np.mean([x["A"] for s, c, x in R if s == w and c == b]) for w in W} for b in S if all(any(s == w and c == b for s, c, _ in R) for w in W)}; print("E3 mean A by push", {b: {w: round(v, 4) for w, v in a.items()} for b, a in A.items()}); print("   falls step by step in", sum(all(A[a][w] < A[b][w] for a, b in zip(sorted(A), sorted(A)[1:])) for w in W), "of", len(W))
    P = pairs(R, .001); print("E4 pairs in one white, different push, A equal within .001:", len(P), "whites", len({p[0] for p in P}), "beat difference", [round(p[1], 2) for p in P], "mean %.2f" % np.mean([p[1] for p in P]) if P else "")
