"""after.py DIR ... : NOT registered.  (1) how large the long-lived rings are against the box; (2) how fast rings shrink, by size.  Lengths in cells, box 128 cells"""
import sys, json, numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from lives import pieces, round_
def span(X, n):   # largest side of the unwrapped ring / box
    D = (X[:, None] - X[None] + n / 2) % n - n / 2; d = np.linalg.norm(D, axis=2); P = np.zeros_like(X); done = np.zeros(len(X), bool); done[0] = True
    for _ in range(len(X) - 1): e = np.where(done[:, None] & ~done[None], d, np.inf); i, j = np.unravel_index(e.argmin(), e.shape); P[j] = P[i] - D[i, j]; done[j] = True
    return np.ptp(P, axis=0).max() / n
def one(f):
    z = np.load(f); V = z["rows"].astype(float); p = json.loads(str(z["params"])); T = np.unique(V[V[:, 1] >= 100, 1]); live, out = [], []
    for t in T:
        P = pieces(V[V[:, 1] == t]); own = {i: j for j, x in enumerate(P) for i in x[:, 0]}; new, taken = [], set()
        for c in live:
            j = [own[i] for i in c["ids"] if i in own]; k = max(set(j), key=j.count) if j else None
            if j and j.count(k) >= .6 * len(j) and k not in taken and P[k][0, 2] == 1 and .75 <= P[k][0, 3] / c["S"][-1][1] <= 1.33: taken.add(k); c["ids"] = P[k][:, 0]; c["S"].append((t, P[k][0, 3], span(P[k][:, 4:7], p["n"]), round_(P[k][:, 4:7], P[k][0, 3], p["n"]))); new.append(c)
            else: out.append(c)
        live = new + [dict(ids=P[k][:, 0], S=[(t, P[k][0, 3], span(P[k][:, 4:7], p["n"]), round_(P[k][:, 4:7], P[k][0, 3], p["n"]))]) for k in range(len(P)) if k not in taken and P[k][0, 2] == 1]
    return p["b"], p["c"], Path(f).stem, [np.array(c["S"]) for c in out + live if len(c["S"]) >= 21]
if __name__ == "__main__":
    F = [f for d in sys.argv[1:] for f in sorted(Path(d).glob("*.npz")) if f.stem not in ("A-228900", "A-228901")]
    with ProcessPoolExecutor(2) as ex: X = list(ex.map(one, F))
    for k in sorted({x[:2] for x in X}):
        R = [(x[2], S) for x in X if x[:2] == k for S in x[3] if np.nanmedian(S[:, 3]) >= .6]; print("== b %.2f c %.2f: round rings living >= 100: %d" % (*k, len(R)))
        for lo, hi in ((25, 60), (60, 120), (120, 200), (200, 300), (300, 450), (450, 700), (700, 2500)):
            q = [((S[i + 10, 1] - S[i, 1]) / 50, (S[i + 10, 1] ** 2 - S[i, 1] ** 2) / 50 / (2 * np.pi) ** 2 * .75 ** 2, j) for j, (_, S) in enumerate(R) for i in range(0, len(S) - 10, 10) if lo <= S[i, 1] < hi]
            if q: q = np.array(q); print("   length %4d-%4d: %3d stretches of 50 from %2d rings, length changes %6.2f per unit, radius^2 %6.2f per unit, share growing %.2f" % (lo, hi, len(q), len(set(q[:, 2])), np.median(q[:, 0]), np.median(q[:, 1]), (q[:, 0] > 0).mean()))
        print("   rings living >= 600:")
        for b, S in R:
            if S[-1, 0] - S[0, 0] >= 600: v = S[-60:]; print("     ", b, "t %4.0f-%4.0f length %4.0f -> %4.0f | side/box median %.2f, smallest ever %.2f, last 300 %.2f" % (S[0, 0], S[-1, 0], S[0, 1], S[-1, 1], np.median(S[:, 2]), S[:, 2].min(), np.median(v[:, 2])))
        W = [S[-1, 0] - f[0, 0] for b, S in R for f in [S[S[:, 2] <= .5]] if len(f)]; print("   from the first moment a ring fits in half the box: still followed for median %.0f, longest %.0f units (%d rings)" % (np.median(W), max(W), len(W)) if W else "")
