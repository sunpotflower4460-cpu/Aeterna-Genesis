"""test.py : (1) kp = kd = 0 is bit-identical to flow2; (2) nothing eaten, nothing made: soap amount falls as exp(-kd t); (3) matter budget closes"""
import sys
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "20261225-flow-food")]
import living, flow2
L = {**living.run.LAW, "un": .2, "hseed": 1, "b": -.2, "chi": -.3, "DF": .1, "r": 1., "eta": "inf", "out": True, "B": 2.5}
for eta in ("inf", .3): a, b = (m.grow({**L, "eta": eta}, 1, 20, n=24, ti=.3) for m in (flow2, living)); print("eta", eta, "same bits:", all(np.array_equal(p, q) for x, y in zip(a, b) for p, q in zip(x, y)))
def soap(P, dt=.05, **k):
    C = []; O = living.grow(P, 1, 100, n=24, ti=.3, dt=dt, watch=lambda now, u, vf, dp: C.append((now, (u.mean() + 1.3) / 2, u.min())), **k); return O, np.array(C)
O, C = soap({**L, "kd": .01}, react=False); print("soap left at t=100: %.4f, exp(-1) = %.4f, least u %.3f (no soap at -1.3)" % (C[-1, 1] / C[0, 1], np.exp(-1), C[:, 2].min()))
for dt in (.05, .025):
    O, C = soap({**L, "kd": .01, "kp": .1, "r": 0.}, dt); M = []
    for t in (0, 48, 100): o = O[t // 4]; M.append(sum(o[k].astype(float).mean() for k in (1, 2, 3, 4 + 1)) + np.interp(t, C[:, 0], C[:, 1]))
    print("no food coming, dt", dt, "matter A+X+Y+c+W at t 0, 48, 100: %.5f %.5f %.5f" % tuple(M), "soap", C[0, 1].round(3), C[-1, 1].round(3))
