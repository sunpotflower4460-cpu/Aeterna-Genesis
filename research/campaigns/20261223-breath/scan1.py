"""scan1.py seed count : 1D pilots, random laws. First look only."""
import sys, json, numpy as np, breath
r = np.random.default_rng(int(sys.argv[1])); B = int(sys.argv[2]); lg = lambda a, b: np.exp(r.uniform(np.log(a), np.log(b), B)); g = lg(.03, 10); sg = -1 if len(sys.argv) > 4 else 1   # 4th word: A pushes soap away (and avoids it)
P = dict(F=lg(.001, .3), g=g, k=g * r.uniform(.05, .8, B), b=sg * lg(.2, 8), chi=sg * r.uniform(.3, 2, B), D=lg(.005, 1), Ds=lg(.02, 5), mean=r.uniform(-.85, -.5, B))
with np.errstate(all="ignore"): L, _ = breath.grow(P, list(range(B)), 1500, dim=1, keep=False, every=4)
o = []
for i in range(B):
    a, c = breath.lasting(L[:, 1, i]), breath.lasting(L[:, 0, i]); st = "nan" if not np.isfinite(L[-1, :, i]).all() else "no soap" if L[-1, 0, i] == 0 else "A gone" if L[-1, 1, i] < 1e-3 else "beat" if a["yes"] else "still"
    o.append(dict({k: round(float(v[i]), 4) for k, v in P.items()}, end=st, A=a, soap=c, last=[round(float(x), 4) for x in L[-1, :, i]]))
json.dump(o, open(f"{sys.argv[3]}/scan1-{sys.argv[1]}{"-away" if sg < 0 else ""}.json", "w"))
