"""alone.py DIR : NOT registered. Starts with no sending point on their own line when the waves are back and no length jump: was that line wholly silent when it began? And how the wholly silent rings ended"""
import sys, numpy as np
from state import *
from whole import pieces, one as whole
def go(f):
    V = np.load(f)["rows"].astype(float); T = tracks(V); w = {}; o = []
    for v in T: w.update({(v[0, 0], t): x for t, x in zip(v[:, 1], med(v[:, 7]))})
    P = {t: {i: p[:, 0] for p in pieces(V[V[:, 1] == t]) for i in p[:, 0]} for t in np.unique(V[:, 1])}
    for v in T:
        if len(v) < 24: continue
        i = v[0, 0]; W = lambda k: np.array([w[(j, v[k, 1])] for j in P[v[k, 1]][i]])
        for k, _, b, c in events([v]):
            if k != "start" or v[b, 1] < 150 or b < 8: continue
            L = v[max(b - 11, 0):c, 3]
            if L.max() / L.min() > 1.25 or np.sum(W(c - 1) >= HI) > 0: continue
            q = [W(k) for k in range(b - 8, b + 1)]
            o.append((int(f.stem[-6:]), v[b, 1], v[b, 2], v[b, 3], len(q[-1]), (q[-1] <= LO).mean(), q[-1].max(), max(x.max() for x in q), min((x <= LO).mean() for x in q)))
    E = []
    for x in whole(f):
        if not x["ring"]: continue
        t = x["t"] + x["followed"]; R = V[(V[:, 1] == t) & (np.abs(V[:, 3] - x["Lend"]) < .01) & (V[:, 2] == 1)]; Z = V[(V[:, 1] == t + 5) & np.isin(V[:, 0], R[:, 0])]
        E.append((int(f.stem[-6:]), x["t"], x["L"], x["followed"], x["Lend"], len(R), len(Z), sorted({(int(a), round(b)) for a, b in Z[:, 2:4]})))
    return o, E
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(go, sorted(Path(sys.argv[1]).glob("*.npz"))))
    A = np.array([x for a, _ in R for x in a]); print("alone starts", len(A)); print("silent share of the line at begin, pct 10/50/90", np.percentile(A[:, 5], (10, 50, 90)).round(2)); print("strongest point on the line at begin", np.percentile(A[:, 6], (10, 50, 90)).round(2))
    print("line had a sender in the 40 units before", int((A[:, 7] >= HI).sum()), "| line wholly silent (>= 90 %%, no sender) for all 40 units before: %d" % ((A[:, 8] >= .9) & (A[:, 7] < HI)).sum()); [print("  ", x.round(2)) for x in A[(A[:, 5] >= .9)]]
    print("silent rings: box, time, length, followed, last length, points, points one look later, the lines they are on then"); [print("  ", *x) for _, e in R for x in e]
