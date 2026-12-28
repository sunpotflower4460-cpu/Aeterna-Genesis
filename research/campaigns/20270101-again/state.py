"""state.py DIR OUT : for every followed point that is silent now (or sends now), its state, and whether its waves begin again (or stop) in the next 50 units"""
import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import dijkstra
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "20261231-stop")); from read import tracks, events, med, HI, LO
n = 128
COL = "box t track hit out over beat wall ring length other along_send along_dist speed dother_100 dlength_50 to_sender born curv".split()
def around(P, w):
    """for every point: distance to another line (way along > 2.5 x straight), way along its own line to the nearest sending point (inf if none), distance to the nearest sending point of another line, bend (1/radius, per cell)"""
    K = cKDTree(P % n, boxsize=n); G = K.sparse_distance_matrix(K, 13, output_type="coo_matrix").tocsr(); g = dijkstra(G); D = np.linalg.norm((P[:, None] - P[None] + n / 2) % n - n / 2, axis=2); far = (g > 2.5 * D) & (D > 0); s = w >= HI
    o = np.where(far, D, np.inf).min(1); a = np.where(s[None], g, np.inf).min(1); b = np.where(far & s[None], D, np.inf).min(1); c = np.full(len(P), np.nan)
    for i in range(len(P)):
        q = np.flatnonzero((g[i] >= 6) & (g[i] <= 13))
        if len(q) >= 2: u = (P[q] - P[i] + n / 2) % n - n / 2; j, k = np.unravel_index(np.argmin(u @ u.T / np.maximum(np.linalg.norm(u, axis=1)[:, None] * np.linalg.norm(u, axis=1)[None], 1e-9)), (len(q),) * 2); A, B = u[j], u[k]; c[i] = 2 * np.linalg.norm(np.cross(A, B)) / max(np.linalg.norm(A) * np.linalg.norm(B) * np.linalg.norm(A - B), 1e-9) if A @ B < 0 else np.nan
    return o, a, b, c
def one(f):
    V = np.load(f)["rows"].astype(float); T = [v for v in tracks(V) if len(v) >= 24]; key = {}; W = {}
    for v in tracks(V):
        for t, i, w in zip(v[:, 1], v[:, 0], med(v[:, 7])): key[(i, t)] = w
    free, near = {}, {}
    for t in np.unique(V[:, 1]):
        a = V[V[:, 1] == t]; s = (a[:, 7] >= HI) & (a[:, 10] >= 15); free[t] = np.median(a[s, 9]) if s.sum() >= 5 else np.nan
        for i, *x in zip(a[:, 0], *around(a[:, 4:7], np.array([key[(i, t)] for i in a[:, 0]]))): near[(i, t)] = x
    R = []
    for v in T:
        E = list(events([v])); w = med(v[:, 7]); fr = med(v[:, 9], 5) - np.array([free[t] for t in v[:, 1]]); wa, ov = med(v[:, 10], 5), med(v[:, 8], 5); N = np.array([near[(v[0, 0], t)] for t in v[:, 1]]); od = med(np.where(np.isfinite(N[:, 0]), N[:, 0], 90), 5)
        for i in range(8, len(v) - 10):
            if v[i, 1] < 150: continue
            q = w[i - 8:i + 1]; kind = 1 if q.min() >= HI else -1 if q.max() <= LO else 0
            if not kind: continue
            hit = any(i < b <= i + 10 for k, _, b, c in E if k == ("start" if kind < 0 else "stop"))
            R.append((int(f.stem[-6:]), v[i, 1], v[i, 0], hit if kind < 0 else hit + 10, w[i], ov[i], fr[i], wa[i], v[i, 2], v[i, 3], od[i], N[i, 1], np.nan, np.linalg.norm((v[i, 4:7] - v[i - 4, 4:7] + n / 2) % n - n / 2) / 20, od[i] - od[i - 20] if i >= 20 else np.nan, v[i, 3] / v[i - 8, 3], N[i, 2], v[0, 1], N[i, 3]))
    return np.array(R)
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: R = np.concatenate(list(ex.map(one, sorted(Path(sys.argv[1]).glob("*.npz")))))
    np.save(sys.argv[2], R.astype("f4")); print(R.shape)
