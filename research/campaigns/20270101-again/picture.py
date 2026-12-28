"""picture.py -> analysis/again.png"""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from front import load, H
from whole import one as whole
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 12.5, "axes.titlelocation": "left"}); B, O, N = "#2a78d6", "#eb6834", "#b5b3ac"
S, C = load(H / "evidence"); f, ax = plt.subplots(2, 2, figsize=(14, 10)); G = "#52514e"
def pair(a, x, y, xl):
    for u, v in zip(x, y): a.plot([0, 1], [u, v], color=N, lw=1.2, zorder=1)
    a.scatter([0] * len(x), x, s=60, color=B, edgecolors="white", zorder=3); a.scatter([1] * len(y), y, s=60, color=O, edgecolors="white", zorder=3); a.set_xlim(-.4, 1.4); a.set_xticks([0, 1], xl)
Z = np.unique(S[:, 0]); by = lambda X, g: [g(X[X[:, 0] == z]) for z in Z]
a = ax[0, 0]; pair(a, by(C, lambda v: 100 * (v[:, 3] <= 20).mean()), by(S, lambda v: 100 * (v[:, 3] <= 20).mean()), ["stays silent", "waves come back"]); a.axhline(60, color=G, lw=1, ls="--"); a.axhline(30, color=G, lw=1, ls="--"); a.text(-.38, 61.5, "lines drawn beforehand: 60 and 30", color=G); a.set_ylim(0, 100); a.set_ylabel("% with a sending point close by\non the same line (within 20 cells)"); a.set_title("1. Waves come back next to a sender (16 boxes)")
a = ax[0, 1]; b = [-1, -.03, -.015, 0, .015, 1]; p, q = S[S[:, 4] <= 20], C[C[:, 4] <= 20]; y = [100 * (n1 := ((p[:, 5] >= l) & (p[:, 5] < h)).sum()) / (n1 + ((q[:, 5] >= l) & (q[:, 5] < h)).sum()) for l, h in zip(b, b[1:])]
a.bar(range(5), y, color=O, width=.7); [a.text(i, v + 1, f"{v:.0f}", ha="center") for i, v in enumerate(y)]; a.set_xticks(range(5), ["below -3", "-3 to -1.5", "-1.5 to 0", "0 to 1.5", "above 1.5"]); a.set_xlabel("beat of the sending neighbour against the free lines\n(x .01 radian per unit; below 0 = slower)"); a.set_ylabel("begins to send, % of the looks compared"); a.set_ylim(0, 70); a.set_title("2. A slower sender wins silence back more often")
a = ax[1, 0]; g = lambda v: np.nanmedian(v[v[:, 4] <= 20, 10]); pair(a, by(C, g), by(S, g), ["beside a sender,\nstays silent", "beside a sender,\nbegins to send"]); a.set_ylim(0, .1); a.set_ylabel("bend of the line there (1 / radius, per cell)"); a.set_title("3. It begins where the line bends more (16 boxes)")
a = ax[1, 1]; W = sorted([x for h in sorted((H / "evidence").glob("*.npz")) for x in whole(h)], key=lambda x: (x["ring"], x["followed"]))
for i, x in enumerate(W): a.plot([0, max(x["followed"], 3)], [i, i], color=B if x["ring"] else N, lw=6, solid_capstyle="butt")
a.plot([], [], color=B, lw=6, label="rings (17)"); a.plot([], [], color=N, lw=6, label="lines round the box (7)"); a.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, .35)); a.set_yticks([]); a.spines["left"].set_visible(False); a.set_xlabel("time it could be followed after the whole line fell silent"); a.set_title("4. Silent all over: 24 lines, none sent all over again")
plt.tight_layout(); plt.savefig(H / "analysis" / "again.png", dpi=125)
