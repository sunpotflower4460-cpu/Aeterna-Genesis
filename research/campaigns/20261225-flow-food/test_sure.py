"""test_sure.py : in the white B0 = 1.9, are the fields the same bit for bit with and without the dye and budget? (small box, to t=200)"""
import sys
import numpy as np
from flow2 import H, run, grow
sys.path[:0] = [str(H.parent / "20261224-flowing-white")]
import flow
from dye import Dye
P = {**run.LAW, "un": .2, "b": -.2, "chi": -.3, "hseed": 1, "DF": .1, "r": 1., "eta": .3, "out": True, "B": 1.9}; k = dict(n=24, ti=.3); np.seterr(all="ignore")
D = Dye(24, .6, [(0., .2), (.01, .2), (.1, .2), (.01, .4), (.1, .4)], mark=lambda u: [u > 0, u < 9]); old = flow.grow(P, 3, 200, **k); new = grow(P, 3, 200, watch=D, budget=True, **k)
print("frames", len(old), "same bit for bit:", all(np.array_equal(a, b) for o, w in zip(old, new) for a, b in zip(o, w[:7])), "| soap cells", int((old[-1][0] > 100).sum()), "| dye of everything stays 1, worst", [float(abs(c[1] - 1).max()) for c in D.C])
