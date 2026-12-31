"""where.py : post-hoc. EVERY body in the kept soap films (also those go.py does not follow: strands that run round the box, bodies with two or more holes). cells; w = runs round the box; holes = 1 - Euler number"""
import sys, numpy as np
from pathlib import Path
from scipy import ndimage as nd
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
def bodies(m):
    l, n = nd.label(m); p = np.arange(n + 1)
    def f(i):
        while p[i] != i: i = p[i]
        return i
    for ax in range(3):
        a, b = np.take(l, 0, ax), np.take(l, -1, ax)
        for i, j in set(zip(a[(a > 0) & (b > 0)], b[(a > 0) & (b > 0)])): p[max(f(i), f(j))] = min(f(i), f(j))
    l = np.array([f(i) for i in range(n + 1)])[l]; out = []
    for i in np.unique(l[l > 0]):
        q = l == i
        if q.sum() < 60: continue
        e = lambda *s: int(np.logical_or.reduce([np.roll(q, tuple(o), (0, 1, 2)) for o in s]).sum())
        import itertools
        c = lambda ax: [o for o in itertools.product(*[(0, 1) if a in ax else (0,) for a in range(3)])]
        chi = e(*c((0, 1, 2))) - sum(e(*c(s)) for s in ((0, 1), (0, 2), (1, 2))) + sum(e(*c((a,))) for a in range(3)) - int(q.sum())
        w = any(np.all(q.any(axis=tuple(b for b in range(3) if b != a))) for a in range(3))
        out.append((int(q.sum()), 1 - chi, w))
    return sorted(out, reverse=True)
if __name__ == "__main__":
    for f in sorted((H / "evidence").glob("*.npz")):
        s = np.load(f)["soap"]; print(f.stem, "films", len(s))
        for k in (0, len(s) // 2, -1): print("   ", k, " ".join(f"{c}:h{h}{'*' if w else ''}" for c, h, w in bodies(s[k] > 100)))
