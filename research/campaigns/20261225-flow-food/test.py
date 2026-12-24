"""test.py : is the looking harmless and right?"""
import json, sys, time
import numpy as np
import flow2
from flow2 import H, run
sys.path[:0] = [str(H.parent / "20261224-flowing-white")]
import flow
from dye import Dye, R
P = {**run.LAW, "un": .2, "b": -.2, "chi": -.3, "hseed": 1, "DF": .1, "r": .5, "eta": .3, "out": True}; k = dict(n=24, ti=.3); np.seterr(all="ignore")
D = Dye(24, .6, [(0., .2), (.01, .2), (.1, .4)], t0=20, mark=lambda u: [u > 0, u < 9]); old = flow.grow(P, 3, 60, **k); new = flow2.grow(P, 3, 60, watch=D, budget=True, **k)
print("fields with looking = flow.py, every frame bit for bit:", all(np.array_equal(a, b) for o, w in zip(old, new) for a, b in zip(o, w[:7])))
Z = sum(w[7] for w in new[1:]); print("food A: change against -use+flow+spread+back, worst cell: %.1e" % abs((new[-1][3] - new[0][3]) - (-Z[0] + Z[1] + Z[2] + Z[3])).max(), "| flow and spread make nothing (box mean): %.1e %.1e" % (abs(Z[1].mean()), abs(Z[2].mean())))
print("dye of 'everything' stays 1, worst:", [float(abs(c[1] - 1).max()) for c in D.C], "| dye stays in 0..1:", [(round(float(c[0].min()), 4), round(float(c[0].max()), 4)) for c in D.C], "| largest number of small steps", D.sub, "| least rho", round(D.low, 4))
u0, u1 = old[5][0] / 100. - 1, old[-1][0] / 100. - 1; print("amount of dye, start and end (must agree):", [(round(float((D.M0[0] * ((1 + D.first) / 2 + s)).sum()), 2) if hasattr(D, "first") else None, round(float((c[0] * ((1 + D.last[0]) / 2 + s)).sum()), 2)) for c, (_, s) in zip(D.C, D.cases)])
# a ball carried by an even stream for one whole box length: what is lost is the error of the method
n, h = 48, .6; g = (np.indices((n,) * 3) - 24) * h; ball = lambda x: -np.tanh((np.sqrt(((np.mod(g - np.array([x, 0, 0])[:, None, None, None] + 14.4, 28.8) - 14.4) ** 2).sum(0)) - 4) / 1.); v = .05; vf = [np.full((n,) * 3, v), np.zeros((n,) * 3), np.zeros((n,) * 3)]; T = Dye(n, h, [(0., .1), (.01, .1)], t0=0, mark=lambda u: [u > 0])
for i in range(int(28.8 / v / .2) // 4 + 1): T(i * .2, ball(i * .2 * v), vf, .2)
u = ball(i * .2 * v); w = (u > 0) * ((1 + u) / 2 + .1); print("ball carried over %.1f lengths: own soap left (Ds 0, .01): " % (i * .2 * v), [round(float((c[0] * w).sum() / w.sum()), 3) for c in T.C])
# only grains changing places in a still ball with nothing outside: must keep; even soap (rho the same everywhere): must spread as exp(-Ds k^2 t)
e = Dye(n, h, [(.1, .1)], t0=0, mark=lambda u: [.5 + .5 * np.sin(2 * np.pi * np.arange(n) / n)[:, None, None] * np.ones((n,) * 3)]); z = np.zeros((n,) * 3)
for i in range(501): e(i * .2, z, None, .2)
print("spreading of dye in even soap, size of the wave after 100: %.4f, exact %.4f" % (2 * abs(np.fft.fft(e.C[0, 0][:, 0, 0])[1]) / n * 1, .5 * np.exp(-.1 * (2 * np.pi / 28.8) ** 2 * 100)))
