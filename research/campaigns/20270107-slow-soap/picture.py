"""picture.py -> analysis/slow-soap.png"""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import test as T
plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 13, "axes.titlelocation": "left"})
S, F = T.load("evidence", dict(push="push", nopush="nopush")), T.load("../20270106-no-beat/evidence", dict(push19="push", nopush="nopush")); K = sorted(S)
f, ax = plt.subplots(1, 2, figsize=(13, 5.6)); B = [[100 * Q[s]["push"]["breath"] for s in K] for Q in (F, S)]; R = [[T.R(Q[s]) for s in K] for Q in (F, S)]
for a, Y, t, l in ((ax[0], B, "The breath became about one sixth", "breath of the pushed rings (% of their size)"), (ax[1], R, "but the beat stayed just as late", "how much later the pushed rings beat\n(equal size, time units)")):
    for y0, y1 in zip(*Y): a.plot([0, 1], [y0, y1], color="#2a78d6", lw=1.6, alpha=.55, marker="o", ms=8, mec="white")
    a.plot([0, 1], [np.median(y) for y in Y], color="#0b0b0b", lw=3, marker="o", ms=10, mec="white", label="median of 8 whites"); a.set_xticks([0, 1], ["soap moves easily\n(M = 1)", "soap moves slowly\n(M = 0.02)"]); a.set_xlim(-.25, 1.35); a.set_ylim(0, None); a.set_title(t); a.set_ylabel(l)
q = np.median(R[0]) * np.median(B[1]) / np.median(B[0]); ax[1].plot([0, 1], [np.median(R[0]), q], color="#eb6834", lw=2, ls="--", label="if the delay shrank with the breath"); ax[0].legend(frameon=False); ax[1].legend(frameon=False, loc="lower left"); plt.tight_layout(); plt.savefig("analysis/slow-soap.png", dpi=150)
