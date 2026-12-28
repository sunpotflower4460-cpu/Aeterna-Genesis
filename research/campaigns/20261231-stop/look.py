"""look.py DIR [from]: chance to stop within the next 10 looks (50 units), for points that send now, by the state of the point now"""
import sys, numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
from read import tracks, events, med, H, HI
np.set_printoptions(precision=3, suppress=True, linewidth=200); t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 150; Q = []; S = []
for fi, f in enumerate(sorted((H / sys.argv[1]).glob("*.npz"))):
    V = np.load(f)["rows"].astype(float); n = 128
    main = {t: np.median(V[V[:, 1] == t, 9]) for t in np.unique(V[:, 1])}
    for v in tracks(V):
        if len(v) < 24: continue
        w = med(v[:, 7]); m = med(v[:, 10], 5); be = med(v[:, 9], 5); ov = med(v[:, 8], 5); sp = np.r_[np.full(4, np.nan), np.linalg.norm((v[4:, 4:7] - v[:-4, 4:7] + n / 2) % n - n / 2, axis=1) / 20]; e = [b for k, _, b, c in events([v]) if k == "stop"]
        for i in range(8, len(v) - 10):
            if w[i - 8:i + 1].min() >= HI and v[i, 1] >= t0: Q.append((fi, v[i, 1], any(i < b <= i + 10 for b in e), m[i], be[i] - main[v[i, 1]], ov[i], v[i, 3], sp[i], v[i, 2], w[i], v[i, 0]))
Q = np.array(Q); print("sending points looked at", len(Q), "stop within 50:", Q[:, 2].mean())
for nm, j, b in (("wall", 3, [0, 7, 9, 11, 13, 15, 19, 25, 60]), ("beat minus the box", 4, [-1, -.01, -.003, 0, .003, .01, .02, 1]), ("over", 5, [0, .02, .05, .1, .15, .25, 2]), ("length", 6, [0, 60, 100, 160, 250, 400, 1e5]), ("speed cells/unit", 7, [0, .02, .05, .1, .2, 9]), ("ring", 8, [-.5, .5, 1.5]), ("out", 9, [.3, .35, .4, .45, .5, .7])):
    print("  %-19s" % nm, "  ".join("%g-%g: %.3f (%d)" % (l, h, Q[(Q[:, j] >= l) & (Q[:, j] < h), 2].mean() if ((Q[:, j] >= l) & (Q[:, j] < h)).any() else np.nan, ((Q[:, j] >= l) & (Q[:, j] < h)).sum()) for l, h in zip(b, b[1:])))
near = Q[:, 3] < 11; print("wall < 11, by speed:", [("%g-%g" % (l, h), round(Q[near & (Q[:, 7] >= l) & (Q[:, 7] < h), 2].mean(), 3), int((near & (Q[:, 7] >= l) & (Q[:, 7] < h)).sum())) for l, h in ((0, .05), (.05, .1), (.1, .2), (.2, 9))])
