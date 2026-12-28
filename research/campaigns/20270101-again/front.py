"""front.py DIR : (1) how each start came about, looked at when the waves are back (>= .3): a sending point within 20 cells along the line one look before? (2) silent points beside a sender (<= 20 cells along the line): what differs between those that begin to send and those that stay silent for 100 units"""
import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from state import *
def one(f):
    V = np.load(f)["rows"].astype(float); T = tracks(V); w = {}; near = {}; free = {}
    for v in T: w.update({(v[0, 0], t): x for t, x in zip(v[:, 1], med(v[:, 7]))})
    at = {t: V[V[:, 1] == t] for t in np.unique(V[:, 1])}
    for t, a in at.items():
        ww = np.array([w[(i, t)] for i in a[:, 0]]); s = (a[:, 7] >= HI) & (a[:, 10] >= 15); free[t] = np.median(a[s, 9]) if s.sum() >= 5 else np.nan; K = cKDTree(a[:, 4:7] % n, boxsize=n); g = dijkstra(K.sparse_distance_matrix(K, 13, output_type="coo_matrix").tocsr(), limit=60); N = around(a[:, 4:7], ww)
        for j, i in enumerate(a[:, 0]):
            q = np.where(ww >= HI, g[j], np.inf); k = int(q.argmin()); near[(i, t)] = (q[k], a[k, 9] - free[t], N[0][j], N[3][j], a[k, 8], N[3][k])
    St, Ct = [], []
    for v in T:
        if len(v) < 24: continue
        x = med(v[:, 7]); od = med(np.array([min(near[(v[0, 0], t)][2], 90) for t in v[:, 1]]), 5); fr = med(v[:, 9], 5) - np.array([free[t] for t in v[:, 1]]); ov = med(v[:, 8], 5)
        row = lambda i, c: (int(f.stem[-6:]), v[i, 1], v[i, 2], near[(v[0, 0], v[c, 1])][0], near[(v[0, 0], v[i, 1])][0], near[(v[0, 0], v[i, 1])][1], fr[i], ov[i], od[i], od[i] - od[max(i - 20, 0)] if i >= 20 else np.nan, near[(v[0, 0], v[i, 1])][3], v[:, 3][max(i - 10, 0):c + 1].max() / v[:, 3][max(i - 10, 0):c + 1].min(), near[(v[0, 0], v[i, 1])][5])
        for k, _, b, c in events([v]):
            if k == "start" and v[b, 1] >= 150 and b >= 8: St.append(row(b - 1, c - 1))
        for i in range(8, len(v) - 20, 4):
            if v[i, 1] >= 150 and x[i - 8:i + 21].max() <= LO: Ct.append(row(i, i))
    return St, Ct
def load(d):
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, sorted(Path(d).glob("*.npz"))))
    return np.array([x for a, _ in R for x in a]), np.array([x for _, b in R for x in b])
if __name__ == "__main__":
    S, C = load(sys.argv[1]); print("starts", len(S), "on rings", int(S[:, 2].sum()), "| stay silent", len(C)); p = lambda v: np.nanpercentile(v, (25, 50, 75)).round(4)
    print("sender within 20 along the line when the waves are back: starts %.2f, stay silent %.2f" % ((S[:, 3] <= 20).mean(), (C[:, 3] <= 20).mean())); far = S[S[:, 3] > 20]; print("  the rest", len(far), "length changed > 1.25 x meanwhile", int((far[:, 11] > 1.25).sum())); print("  just before it begins: sender within 20: %.2f; length changed > 1.25: starts %.2f" % ((S[:, 4] <= 20).mean(), (S[:, 11] > 1.25).mean()), "stay (50 units) %.2f" % (C[:, 11] > 1.25).mean())
    a, b = S[S[:, 4] <= 20], C[C[:, 4] <= 20]; print("beside a sender: begin", len(a), "stay", len(b))
    for nm, j in (("beat of the sender", 5), ("own beat", 6), ("waves passing over", 7), ("other line", 8), ("other line, change in 100", 9), ("bend here", 10), ("bend at the sender", 12)):
        u = [np.nanmedian(a[a[:, 0] == z, j]) > np.nanmedian(b[b[:, 0] == z, j]) for z in np.unique(a[:, 0]) if (a[:, 0] == z).sum() >= 5 and (b[:, 0] == z).sum() >= 5]; print("   %-26s begin" % nm, p(a[:, j]), "stay", p(b[:, j]), "boxes higher %d/%d" % (sum(u), len(u)))
    for nm, X in (("starts", S), ("stay", C)): print(nm, "other line went away by >= 4 in 100: %.2f, came nearer by >= 4: %.2f" % (np.mean(X[np.isfinite(X[:, 9]), 9] >= 4), np.mean(X[np.isfinite(X[:, 9]), 9] <= -4)))
