"""join.py DIR [N] : rings that were silent all over (>= 90 % of their points <= .12, none >= .3) for N looks (default 4 = 20 units, 5 units a look), and what became of them. Those that joined another line: the piece that was the ring (the patch) is followed for up to 200 units after joining. A point belongs to the patch if it was followed out of it, or, when new, if the nearest point one look before (<= 10 cells) belonged to it"""
import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import dijkstra
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "20261231-stop"), str(H.parent / "20270101-again")]
from read import tracks, med, HI, LO
from whole import pieces
n = 128; BACK = 40
def along(P): return dijkstra(cKDTree(P % n, boxsize=n).sparse_distance_matrix(cKDTree(P % n, boxsize=n), 13, output_type="coo_matrix").tocsr())
class Box:
    def __init__(s, f):
        s.V = np.load(f)["rows"].astype(float); s.w = {}; s.T = np.unique(s.V[:, 1]); s.at = {t: s.V[s.V[:, 1] == t] for t in s.T}
        for v in tracks(s.V): s.w.update({(v[0, 0], t): x for t, x in zip(v[:, 1], med(v[:, 7]))})
    def out(s, ids, t): return np.array([s.w[(i, t)] for i in ids])
    def patch(s, ids, t, m=BACK):   # looks after t: number of points, share that sends, share silent, distance to the nearest sender outside the patch, sending share of the rest of its line
        o, ids = [], set(ids)
        for k in range(m):
            t0, t = t, t + 5
            if t not in s.at: break
            a, b = s.at[t0], s.at[t]; K = cKDTree(a[:, 4:7] % n, boxsize=n); had = set(a[:, 0]); d, j = K.query(b[:, 4:7] % n); q = np.array([(i in ids) if i in had else (e <= 10 and a[g, 0] in ids) for i, e, g in zip(b[:, 0], d, j)])
            if not q.any(): break
            ids = set(b[q, 0]); w = s.out(b[:, 0], t); g = along(b[:, 4:7]); snd = (w >= HI) & ~q; line = np.isfinite(g[q]).any(0) & np.isin(b[:, 3], b[q, 3]) & ~q; o.append((q.sum(), (w[q] >= HI).mean(), (w[q] <= LO).mean(), g[q][:, snd].min() if snd.any() else np.inf, (w[line] >= HI).mean() if line.any() else np.nan, line.sum(), w[q].max()))
        return np.array(o)
def one(f, N=4):
    B = Box(f); live, chains = [], []
    for t in B.T:
        P = pieces(B.at[t]); own = {i: j for j, p in enumerate(P) for i in p[:, 0]}; new, taken = [], set(); W = [B.out(p[:, 0], t) for p in P]; st = [(p[0, 2], p[0, 3], (w <= LO).mean() >= .9 and (w < HI).all(), len(p)) for p, w in zip(P, W)]
        for c in live:
            j = [own[i] for i in c["ids"] if i in own]; k = max(set(j), key=j.count) if j else None
            if j and j.count(k) >= .6 * len(j) and k not in taken and .75 <= st[k][1] / c["S"][-1][1] <= 1.33: taken.add(k); c["ids"] = P[k][:, 0]; c["S"].append(st[k]); c["t"] = t; new.append(c)
            else: c["end"] = "gone" if not j else "bigger" if st[k][1] > c["S"][-1][1] else "smaller"; c["to"] = None if not j else st[k]; chains.append(c)
        live = new + [dict(ids=P[k][:, 0], S=[st[k]], t=t, end="still there", to=None) for k in range(len(P)) if k not in taken]
    R = []
    for c in chains + live:
        S = c["S"]
        if len(S) < N or not S[-1][0] or c["t"] < 150 or not all(x[2] for x in S[-N:]): continue
        r = dict(box=int(f.stem[-6:]), t=int(c["t"]), L=round(S[-1][1]), points=len(c["ids"]), silent=5 * next((i for i, x in enumerate(S[::-1]) if not x[2]), len(S)), end=c["end"], to=(c["to"] and (int(c["to"][0]), round(c["to"][1]))))
        if c["end"] == "bigger": r["o"] = B.patch(c["ids"], c["t"])
        R.append(r)
    return R
def load(d, N=4):
    F = sorted(Path(d).glob("*.npz"))
    with ProcessPoolExecutor(4) as ex: return [r for x in ex.map(one, F, [N] * len(F)) for r in x]
def back(o, m=8): return bool(len(o) >= m and any((o[i:i + m, 1] >= .5).all() for i in range(len(o) - m + 1)))      # at least half of the patch sends for 40 units
if __name__ == "__main__":
    R = load(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4); print("rings silent all over at their end:", len(R), {k: sum(r["end"] == k for r in R) for k in ("gone", "smaller", "bigger", "still there")})
    for r in R:
        o = r.pop("o", None); print({k: v for k, v in r.items()}, "" if o is None or not len(o) else "| followed %d | back %s, some point sends %s | sends %% at 0,25..: %s | nearest sender outside at first look %.0f | rest of line sends: first %.2f last %.2f (%d points)" % (5 * len(o), back(o), bool((o[:, 1] > 0).any()), (100 * o[::5, 1]).round().astype(int), o[0, 3], o[0, 4], o[-1, 4], o[0, 5]))
