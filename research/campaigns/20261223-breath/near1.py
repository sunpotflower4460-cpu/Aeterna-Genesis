"""near1.py seed count DIR : 1D pilots around the one law whose beat stayed on a finer grid"""
import sys, json, numpy as np, breath
C = dict(F=.0527, g=2.2558, k=.1615, b=-1.4682, chi=-.3007, D=.0251, Ds=1.018); r = np.random.default_rng(int(sys.argv[1])); B = int(sys.argv[2])
P = {k: v * np.exp(r.uniform(-np.log(3), np.log(3), B)) for k, v in C.items()}; P["mean"] = r.uniform(-.88, -.6, B)
with np.errstate(all="ignore"): L, O = breath.grow(P, list(range(B)), 1200, n=64, h=.45, dim=1, every=2)
u = np.array([x[0] for x in O]) / 100. - 1; o = []
for i in range(B):
    f = np.fft.rfft(u[len(u) // 2:, i], axis=1); j = 1 + abs(f[:, 1:6]).mean(0).argmax(); mv = np.ptp(np.unwrap(np.angle(f[:, j]))) / 2 / np.pi * 28.8 / j
    o.append(dict({k: round(float(v[i]), 4) for k, v in P.items()}, ok=bool(np.isfinite(L[-1, :, i]).all()), last=[round(float(x), 4) for x in L[-1, :, i]], soap=breath.lasting(L[:, 5, i]), A=breath.lasting(L[:, 1, i]), moved=round(float(mv), 2)))
json.dump(o, open(f"{sys.argv[3]}/near1-{sys.argv[1]}.json", "w"))
