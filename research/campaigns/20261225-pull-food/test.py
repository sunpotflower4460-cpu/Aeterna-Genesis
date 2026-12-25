"""test.py : (1) g = 0 bit-identical to living.py; (2) even white: g does nothing; (3) no reactions: A and X amounts kept, and A settles as A ~ exp(-g X); (4) matter budget closes; (5) finer step, same answer"""
import sys
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "20261225-living-ring")]
import living, pull
L = {**pull.run.LAW, "un": .2, "hseed": 1, "b": -.2, "chi": -.3, "DF": .1, "r": .2, "eta": "inf", "out": True, "B": 2.1, "noise": .3, "mean": -.92, "kp": .009, "kd": .003, "cb": .06, "a0": 1.}
G = lambda m, P, T=40, **k: m.grow(P, 1, T, n=24, ti=.3, **k)
for e in ("inf", .3): a, b = G(living, {**L, "eta": e}, 20), G(pull, {**L, "eta": e, "g": 0.}, 20); print("eta", e, "g 0 same bits:", all(np.array_equal(p, q) for x, y in zip(a, b) for p, q in zip(x, y)))
E = {**L, "un": 0., "noise": 0.}; a, b = G(pull, E), G(pull, {**E, "g": -.5}); print("even white, biggest change by g:", max(float(abs(p.astype(float) - q).max()) for x, y in zip(a, b) for p, q in zip(x[:6], y[:6])))
P = {**L, "g": -.5, "kp": 0., "kd": 0., "r": 0.}; O = G(pull, P, 400, react=False); f = [float(np.mean(O[i][k])) for i in (0, -1) for k in (1, 3)]; X, A = O[-1][1].astype(float), O[-1][3].astype(float); q = np.log(A) - .5 * X; print("no reactions: X %.5f A %.5f -> X %.5f A %.5f" % tuple(f), "| A in / out of soap %.3f" % (A[O[-1][0] > 100].mean() / A[O[-1][0] < 40].mean()), "| spread of ln A + g X %.4f against ln A %.4f" % (q.std(), np.log(A).std()))
R = {}
for dt in (.05, .025):
    C = []; O = pull.grow({**L, "g": -.5, "r": 0.}, 1, 100, n=24, ti=.3, dt=dt, watch=lambda now, u, vf, dp: C.append((now, (u.mean() + 1.3) / 2))); C = np.array(C); M = [sum(O[t // 4][k].astype(float).mean() for k in (1, 2, 3, 5)) + np.interp(t, C[:, 0], C[:, 1]) for t in (0, 48, 100)]; R[dt] = O[-1]; print("dt", dt, "matter A+X+Y+c+W: %.5f %.5f %.5f" % tuple(M))
print("fields at t=100, dt .05 against .025: X %.4f A %.4f (mean difference / mean)" % tuple(abs(R[.05][k] - R[.025][k]).mean() / R[.025][k].mean() for k in (1, 3)))
