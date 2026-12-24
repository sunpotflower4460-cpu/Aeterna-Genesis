"""fast.py : donut.ends with the same definition and the same answer, on the list of cells instead of the whole volume (a long tangled line of vanishing light took hours). Run it: test against the old one."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
N26 = np.array([(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)])
def make(whole):
    def ends(m, step=3, starts=8):
        w = whole(m); P = np.argwhere(w); K = len(P); idx = np.full(w.shape, -1); idx[tuple(P.T)] = np.arange(K); nb = np.stack([idx[tuple((P + o).T)] for o in N26], 1); cr = nb[:, np.abs(N26).sum(1) == 1]; best = 0
        i, j = np.where(nb >= 0); j = nb[i, j]
        for p in np.linspace(0, K - 1, starts).astype(int):
            D = np.full(K, -1); D[p] = 0; cur = np.array([p]); d = 0
            while len(cur): d += 1; q = (nb if d % 2 else cr)[cur].ravel(); q = q[q >= 0]; cur = np.unique(q[D[q] < 0]); D[cur] = d
            lv = D // step; s = lv[i] == lv[j]; k, lab = connected_components(coo_matrix((np.ones(s.sum(), bool), (i[s], j[s])), (K, K)), directed=False)
            up = np.zeros(k, bool); up[lab[i[lv[j] == lv[i] + 1]]] = True; size = np.bincount(lab, minlength=k); L = np.zeros(k, int); L[lab] = lv; best = max(best, int(((L >= 1) & ~up & (size >= 8)).sum()))
        return best
    return ends
if __name__ == "__main__":
    import time; from scipy import ndimage; from phase import *; import donut as _d
    old, new = OLD_ENDS, donut.ends; rng = np.random.default_rng(3); seen = []; bad = 0; T = [0, 0]
    def comp(m):
        global bad
        if tori.wraps(m) or m.sum() < 12 or m.sum() > 6000: return
        t = time.time(); a = old(m); T[0] += time.time() - t; t = time.time(); b = new(m); T[1] += time.time() - t; seen.append(a); bad += a != b
    for n, s in ((32, 1.5), (32, 2.5), (40, 2.)):
        for r in range(3):
            z = [ndimage.gaussian_filter(rng.normal(size=(n,) * 3), s, mode="wrap") for _ in "ab"]; tp = near(turns(np.angle(z[0] + 1j * z[1])))
            for M in (tp, z[0] > 1.2 * z[0].std()):
                lab, k = ndimage.label(M, np.ones((3, 3, 3)))
                for v in range(1, k + 1): comp(lab == v)
    print(len(seen), "pieces, different answers:", bad, "| ends seen", {int(e): seen.count(e) for e in set(seen)}, "| seconds old, new: %.1f %.1f" % tuple(T))
