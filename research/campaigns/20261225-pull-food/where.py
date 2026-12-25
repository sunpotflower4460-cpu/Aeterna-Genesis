"""where.py G B KP D R WASH T TM : small box (24^3, about one piece): where A, B, X, Y are, and what is eaten. For understanding only"""
import sys, numpy as np, pull
sys.path.append(str(pull.H.parent / '20261225-flow-food')); from beat import beats
g, B, kp = map(float, sys.argv[1:4]); D = float(sys.argv[4]) if len(sys.argv) > 4 else .01; R = float(sys.argv[5]) if len(sys.argv) > 5 else .2; ws = float(sys.argv[6]) if len(sys.argv) > 6 else 1.; T = int(sys.argv[7]) if len(sys.argv) > 7 else 600; tm = float(sys.argv[8]) if len(sys.argv) > 8 else 0.; L = {**pull.run.LAW, "un": .2, "hseed": 1, "b": -.2, "chi": -.3, "DF": .1, "r": R, "D": D, "Dy": D, "eta": "inf", "out": True, "noise": .3, "mean": -.92, "wash": ws, "tm": tm, "kp": kp, "kd": .003, "cb": .06, "a0": 1., "slim": True}
O = pull.grow({**L, "g": g, "B": B}, 1, T, n=24, ti=.3, budget=True); r = []
for o in O[(150 if T > 1000 else 50):]:
    i, e = o[0] > 100, o[0] < 40; r.append([*(o[k][i].mean() for k in (1, 2, 3, 4)), *(o[k][e].mean() for k in (1, 2, 3, 4)), o[7][1, 0] / i.mean(), o[7][1, 4] / i.mean(), i.sum()])
r = np.array(r); m = r.mean(0); c = lambda a, b: np.corrcoef(r[:, a], r[:, b])[0, 1]
print(f"g {g} B {B} kp {kp} D {D} r {R} wash {ws} tm {tm} | in X %.2f Y %.2f A %.3f B %.3f | out X %.2f Y %.2f A %.3f B %.3f | eaten per soap cell A %.4f B %.4f | cells %.0f" % tuple(m), "cells every 100:", [int((o[0] > 100).sum()) for o in O[::25]], "| swing of X inside %.2f-%.2f" % (r[:, 0].min(), r[:, 0].max()), "| same-time link X inside with A inside %.2f, with A eaten %.2f" % (c(0, 2), c(0, 8)))
X = [float(o[1][o[0] > 100].mean()) for o in O[50:]]; b = beats(X); print("   ^ beats from 200:", b["n"], [int(q + 200) for q in b["at"]], b["height"], b["beats"])
