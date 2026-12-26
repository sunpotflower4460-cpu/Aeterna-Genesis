"""test.py : (1) no switch: bit-identical to pull.py; (2) an even white: the switches change nothing in the shape; (3) matter budget with the switches"""
import sys, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "20261225-pull-food")]
import pull, split
L = {**pull.run.LAW, "un": .2, "hseed": 1, "b": -.2, "chi": -.3, "DF": .1, "r": .2, "eta": "inf", "out": True, "B": 2.1, "noise": .3, "mean": -.92, "kp": .008, "kd": .003, "cb": .06, "a0": 1.}
G = lambda m, P, T=40, **k: m.grow(P, 1, T, n=24, ti=.3, **k)
for e in ({}, {"g": -.3, "tm": 200.}): a, b = G(pull, {**L, **e}), G(split, {**L, **e}); print(e, "same bits:", all(np.array_equal(p, q) for x, y in zip(a, b) for p, q in zip(x, y)))
for w in ({}, {"mkavg": 1}, {"puavg": 1}, {"mkavg": 1, "puavg": 1}):
    C = []; O = split.grow({**L, "r": 0., "tm": 200., **w}, 1, 200, n=24, ti=.3, watch=lambda now, u, vf, dp: C.append((now, (u.mean() + 1.3) / 2))); C = np.array(C); M = [sum(O[t // 4][k].astype(float).mean() for k in (1, 2, 3, 5)) + np.interp(t, C[:, 0], C[:, 1]) for t in (0, 100, 200)]; print(w, "matter A+X+Y+c+W %.5f %.5f %.5f (thin broth equals its own decay)" % tuple(M), "least X %.3f" % min(o[1].min() for o in O[2:]))
