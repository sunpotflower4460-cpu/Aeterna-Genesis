"""picture.py -> analysis/no-beat.png"""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import test as T
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 12, "axes.titlelocation": "left"})
Q = sorted(T.Q.items()); f, ax = plt.subplots(1, 2, figsize=(15, 5.8), gridspec_kw=dict(width_ratios=[1.25, 1])); a = ax[0]; K = ("nopush", "push15", "push17", "push19"); y0 = [0, 1.3, 2.3, 3.3]
for s, w in Q:
    odd = s == 229408; a.plot(y0, [w[k]["size"] for k in K], color="#e34948" if odd else "#2a78d6", lw=1.8, alpha=1 if odd else .6, zorder=3 if odd else 2)
    for x, k in zip(y0, K): a.scatter(x, w[k]["size"], s=60, zorder=4, facecolor="white" if w[k]["big"] else ("#e34948" if odd else "#2a78d6"), edgecolor="#e34948" if odd else "#2a78d6", lw=1.6)
a.set_xticks(y0, ["almost no push\n(beat)", "push\nNO beat (1.5)", "push\nNO beat (1.7)", "push\nBEAT (1.9)"]); a.set_ylabel("size of the rings in the box (cells)"); a.set_title("Rings are as large without a beat as with it\none line = one white; open mark = a very big ball is in the box; red = white 8, the only one that jumps"); a = ax[1]
for k, c, m, nm in (("nopush", "#eb6834", "o", "almost no push"), ("push19", "#256abf", "^", "push")): a.scatter([w[k]["size"] for _, w in Q], [w[k]["spacing"] for _, w in Q], color=c, marker=m, s=70, edgecolor="white", label=nm)
x = np.linspace(860, 1700, 90); s0, y = np.array([w["nopush"]["size"] for _, w in Q]), np.array([w["nopush"]["spacing"] for _, w in Q]); c = np.mean(y + 7.298 * 1000 / s0); a.plot(x, c - 7298 / x, color="#eb6834", lw=1.4, alpha=.7, label="registered curve through 'almost no push'")
a.set_title("At the same size, a pushed ring beats slower"); a.set_xlabel("size of the rings (cells)"); a.set_ylabel("time between beats"); a.legend(frameon=False, loc="lower right"); plt.tight_layout(); plt.savefig("analysis/no-beat.png", dpi=120)
