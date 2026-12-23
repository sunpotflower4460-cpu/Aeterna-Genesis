"""fate(F, P): every one-hole, box-free piece from the first frame it is seen, followed by largest overlap: when does its hole go, and how? Turns, size at each frame."""
import numpy as np
import push
ring = push.ring; S = ring.tori.shape
def middle(m):
    n = m.shape[0]; v = np.argwhere(m); return [round(float(x), 2) for x in np.angle(np.exp(2j * np.pi * v / n).mean(0)) * n / 2 / np.pi % n]
def fate(F, P, ev=20, t0=80):
    live, out = [], []
    for i in range(t0 // ev, len(F)):
        rep = S.report(F[i] > 100, 20); new = []
        for q in rep:
            old = [L for L in live if (L["m"] & q["mask"]).sum() > .3 * L["m"].sum()]; hole = q["handles"] == 1 and not ring.tori.wraps(q["mask"])
            for L in old:
                if not hole or len(old) > 1: L["end"] = "merged" if len(old) > 1 or q["cells"] > 1.4 * L["log"][-1][1] else "hole closed" if q["handles"] == 0 else "other"; L["t_end"] = i * ev; live = [x for x in live if x is not L]
            if hole:
                k = ring.twist(q["mask"], P[i]); row = (i * ev, int(q["cells"]), None if k[0] is None else abs(k[0]), k[1], round(float(abs(P[i][q["mask"]]).mean()), 2), *push.size(q["mask"]), bool(ring.donut.ends(q["mask"]) == 1), middle(q["mask"])); L = old[0] if len(old) == 1 else dict(log=[], end=None, t_end=None)
                L["m"] = q["mask"]; L["log"].append(row); new.append(L); live = [x for x in live if x is not L]
        for L in live: L["end"], L["t_end"] = L["end"] or "gone", i * ev
        for L in new:
            if not any(L is x for x in out): out.append(L)
        live = new
    for L in out: L.pop("m")
    return out
