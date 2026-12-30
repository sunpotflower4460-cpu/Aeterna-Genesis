"""after.py : after the registered reading (not registered). (1) raw delay without any size correction (2) other corrections (3) single rings of nearly equal size (4) breath against delay (5) very big balls"""
import numpy as np
import test as T
S, F = T.load("evidence", dict(push="push", nopush="nopush")), T.load("../20270106-no-beat/evidence", dict(push19="push", nopush="nopush"))
for nm, Q in (("M .02", S), ("M 1", F)):
    W = [w for _, w in sorted(Q.items())]; g = lambda k, q: np.array([w[k][q] for w in W]); s0, y0, s1, y1 = g("nopush", "size"), g("nopush", "spacing"), g("push", "size"), g("push", "spacing")
    print("----", nm); print("size push - nopush", np.round(s1 - s0), "median %.0f" % np.median(s1 - s0)); print("(1) raw delay", np.round(y1 - y0, 2), "median %.2f" % np.median(y1 - y0))
    for a, f in (("1/size", lambda s: 1000 / s), ("log size", np.log), ("straight", lambda s: s / 1000)):
        for who, s, y in (("no push", s0, y0), ("push", s1, y1)): c = np.polyfit(f(s), y, 1); print("(2)", a, "fitted on", who, "slope %.2f" % c[0], np.round((y1 - c[0] * f(s1)) - (y0 - c[0] * f(s0)), 2))
    D = []
    for w in W:
        P = [(a["spacing"] - b["spacing"]) for a in w["push"]["R"] for b in w["nopush"]["R"] if abs(a["size"] / b["size"] - 1) <= .05]; D.append(round(float(np.mean(P)), 2) if P else None)
    print("(3) rings within 5 % of each other's size, white by white, raw delay", D)
    r = np.array([T.R(w) for w in W]); print("(4) breath of pushed rings %", np.round(100 * g("push", "breath"), 2), "delay", np.round(r, 2)); print("(5) very big ball: push", sum(w["push"]["big"] for w in W), "nopush", sum(w["nopush"]["big"] for w in W), "of 8; |drift of size| % push", np.round(100 * g("push", "drift"), 1), "nopush", np.round(100 * g("nopush", "drift"), 1))
