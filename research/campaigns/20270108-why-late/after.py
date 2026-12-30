"""after.py : after the registered reading, not registered"""
import numpy as np
from same import load
from test import left
Z = load("evidence"); R = [z for z in Z if z[2]["kind"] == "ring"]; hi = -.2
def say(nm, R):
    D, L = left(R, "1/vol", hi)[1], left(R, "A", hi)[1]; print(nm, "rings", len(R), "fraction left", [round(L[w] / D[w], 2) for w in D], "median %.2f" % np.median([L[w] / D[w] for w in D]))
say("(1) all", R); say("(1) without rings whose place does not fit the record", [z for z in R if z[2]["fit"] <= 1.5])
g = lambda f, k: np.array([z[2][k] for z in R if f(z[1])]); U, P = lambda b: b == -.002, lambda b: b != -.002
for k in ("A", "vol"):
    q0, y0, q1, y1 = g(U, k), g(U, "spacing"), g(P, k), g(P, "spacing"); c = np.polyfit(q0, y0, 1); e = y1 - np.polyval(c, q1); print("(2) line beat(%s) from the UNPUSHED rings only (%d), then the pushed rings (%d): they are late by %.2f on average, scatter %.2f; range of %s unpushed %.4g-%.4g pushed %.4g-%.4g, inside the range %d: late by %.2f" % (k, len(q0), len(q1), e.mean(), e.std(), k, q0.min(), q0.max(), q1.min(), q1.max(), (w := (q1 >= q0.min()) & (q1 <= q0.max())).sum(), e[w].mean()))
q, y = g(lambda b: 1, "A"), g(lambda b: 1, "spacing"); print("(3) all rings, all pushes: beat against A, corr %.4f; against size %.4f" % (np.corrcoef(q, y)[0, 1], np.corrcoef(g(lambda b: 1, "vol"), y)[0, 1]))
B = [z for z in Z if z[2]["kind"] == "ball" and z[2]["vol"] < 850]
for lo, h in ((300, 400), (500, 850)): print("(4) balls %d-%d:" % (lo, h), {b: ("n %d A %.4f beat %.2f" % (len(v), np.mean([z["A"] for z in v]), np.mean([z["spacing"] for z in v])) if (v := [z[2] for z in B if z[1] == b and lo <= z[2]["vol"] < h]) else None) for b in (-.002, -.1, -.2)})
for k in ("thick", "pace", "edge", "peak"): s, d = left([(a, b, {**x, "spacing": x[k]}) for a, b, x in R], "1/vol", hi); print("(5) at equal size, push -.2 changes %s by" % k, [round(v, 3) for v in d.values()])
s, d = left([(a, b, {**x, "spacing": x["A"]}) for a, b, x in R], "1/vol", hi); print("(5) and A by", [round(v, 4) for v in d.values()])
