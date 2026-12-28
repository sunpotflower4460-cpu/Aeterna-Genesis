"""after.py : NOT registered, written after reading test.txt. Old 32 boxes (where the lines were drawn) against the new 32: long enough followed only; how the count depends on the bar; what the line they joined did"""
from test import back   # before join, which puts other folders first
import numpy as np, join
from scipy.stats import fisher_exact
join.Box.patch.__defaults__ = (100,)
if __name__ == "__main__":
    G = {"old": ["../20261231-stop/evidence", "../20270101-again/evidence"], "new": ["evidence"]}; Q = {}
    for g, D in G.items():
        J = [r for d in D for r in join.load(d) if r["end"] == "bigger" and len(r.get("o", ()))]; b = np.array([back(r["o"]) is not None for r in J]); f = np.array([5 * len(r["o"]) for r in J]); Q[g] = (b.sum(), len(b)); m = np.array([r["o"][:, 1].max() for r in J]); s = np.array([r["o"][0, 3] <= 20 for r in J])
        print(g, "joined", len(J), "back", b.sum(), "| followed >= 300 or back: %d of %d" % (b.sum(), ((f >= 300) | b).sum()), "| any point ever sends", (m > 0).sum(), "| at least half at some look", (m >= .5).sum(), "| no point at all", (m == 0).sum(), "| median length %.0f, t %.0f, followed %.0f" % tuple(np.median(v) for v in ([r["L"] for r in J], [r["t"] for r in J], f)))
        e = np.array([[r["o"][0, 4], r["o"][min(len(r["o"]), 20) - 1, 4]] for r in J if np.isfinite(r["o"][0, 4]) and np.isfinite(r["o"][min(len(r["o"]), 20) - 1, 4])]); print("    the line it joined, share that sends: at joining %.2f, 100 later %.2f (median); none sending at joining %d of %d; less %d more %d same %d" % (*np.median(e, 0), (e[:, 0] == 0).sum(), len(e), (e[:, 1] < e[:, 0]).sum(), (e[:, 1] > e[:, 0]).sum(), (e[:, 1] == e[:, 0]).sum()))
        print("    sender within 20 at joining: some point sends within 200: near %d of %d, others %d of %d" % (sum((r["o"][:40, 1] > 0).any() for r, k in zip(J, s) if k), s.sum(), sum((r["o"][:40, 1] > 0).any() for r, k in zip(J, s) if not k), (~s).sum()))
    a, b = Q["old"], Q["new"]; print("old %d/%d against new %d/%d: Fisher p %.3f" % (*a, *b, fisher_exact([[a[0], a[1] - a[0]], [b[0], b[1] - b[0]]])[1]), "| together %d of %d" % (a[0] + b[0], a[1] + b[1]))
