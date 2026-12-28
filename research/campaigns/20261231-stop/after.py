"""after.py : looks made AFTER the lines were read (not registered)"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import dijkstra
from read import *
n = 128; rng = np.random.default_rng(0); S, C, cnt = [], [], []
def other(P, x):
    """distance from x to the nearest point of a line that is NOT its near neighbour along the line (way along the line > 2.5 x the straight distance)"""
    K = cKDTree(P % n, boxsize=n); G = K.sparse_distance_matrix(K, 13, output_type="coo_matrix").tocsr(); i = int(K.query(x)[1]); g = dijkstra(G, indices=i); d = np.linalg.norm((P - P[i] + n / 2) % n - n / 2, axis=1); far = (g > 2.5 * d) & (d > 0); j = np.where(far, d, 1e9).argmin(); return (d[j], np.isfinite(g[j])) if far.any() else (np.nan, False)
for f in sorted((H / "evidence").glob("*.npz")):
    V = np.load(f)["rows"].astype(float); at = {t: V[V[:, 1] == t] for t in np.unique(V[:, 1])}; free = {t: np.median(a[(a[:, 7] >= HI) & (a[:, 10] >= 15), 9]) if ((a[:, 7] >= HI) & (a[:, 10] >= 15)).sum() >= 5 else np.nan for t, a in at.items()}; s, c = [], []; k0 = [0, 0]
    for v in tracks(V):
        if len(v) < 24: continue
        w, m, fr = med(v[:, 7]), med(v[:, 10], 5), med(v[:, 9], 5) - np.array([free[t] for t in v[:, 1]]); E = list(events([v]))
        for k, _, b, e in E:
            if v[b, 1] >= 150: k0[k == "start"] += 1
            if k == "stop" and b >= 10 and v[b, 1] >= 150: s.append((np.nanmean(fr[b - 10:b - 3]), abs(np.nanmean(fr[e:e + 8])), m[b - 10], m[b - 20] if b >= 20 else np.nan, m[b - 40] if b >= 40 else np.nan, v[b, 2], *other(at[v[b - 4, 1]][:, 4:7], v[b - 4, 4:7]), 5 * (e - b), v[b - 10, 7]))
        i = rng.integers(10, max(11, len(v) - 20))
        if len(v) > 31 and v[i, 1] >= 150 and w[i - 8:i + 21].min() >= HI: c.append((np.nanmean(fr[i - 10:i - 3]), 0, m[i - 10], np.nan, np.nan, v[i, 2], *other(at[v[i - 4, 1]][:, 4:7], v[i - 4, 4:7]), 0, v[i - 10, 7]))
    S += [(f.stem[-2:], *x) for x in s]; C += [(f.stem[-2:], *x) for x in c]; cnt.append(k0)
cnt = np.array(cnt); print("stops, starts per box", cnt.tolist(), "sum", cnt.sum(0)); S, C = np.array(S, float), np.array(C, float); sh = lambda v: round(float(np.mean(v[np.isfinite(v)])), 2)
for nm, X in (("all stops", S), ("stops on rings", S[S[:, 6] == 1]), ("stops on lines round the box", S[S[:, 6] == 0]), ("go on sending", C), ("go on, near wall", C[C[:, 3] < 11])):
    a = X[np.isfinite(X[:, 1])]; o = X[:, 7]; print("%-28s" % nm, len(X), "| faster than the free ones %.2f, difference quarters" % np.mean(a[:, 1] > 0), np.percentile(a[:, 1], (25, 50, 75)).round(4), "| |difference| before %.4f after %.4f" % (np.median(abs(a[:, 1])), np.nanmedian(a[:, 2])), "| wall < 11, 50 100 200 before", *[round(float(np.mean(v[np.isfinite(v)] < 11)), 2) if np.isfinite(v).any() else None for v in X[:, 3:6].T], "| other line: quarters", np.nanpercentile(o, (25, 50, 75)).round(0), "within 30 cells", sh((o < 30).astype(float)), "same line", sh(X[:, 8]), "| out 50 before %.2f" % np.median(X[:, 10]), "| time to silence %.0f" % np.median(X[:, 9]))
u = [b for b in np.unique(S[:, 0]) if (S[:, 0] == b).sum() >= 5]; print("boxes where most stops were faster", sum(np.mean((q := S[S[:, 0] == b, 1])[np.isfinite(q)] > 0) > .5 for b in u), "of", len(u), "; |difference| smaller after", sum(np.nanmedian(S[S[:, 0] == b, 2]) < np.nanmedian(abs(S[S[:, 0] == b, 1])) for b in u))
np.savez(H / "analysis" / "after.npz", S=S, C=C)
