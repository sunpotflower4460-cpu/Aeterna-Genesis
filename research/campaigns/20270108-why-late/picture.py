"""picture.py -> analysis/why-late.png"""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from same import load
plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 13, "axes.titlelocation": "left"})
R = [z for z in load("evidence") if z[2]["kind"] == "ring" and z[2]["fit"] <= 1.5]; f, ax = plt.subplots(1, 2, figsize=(13, 5.6), sharey=True)
for a, k, t, l in ((ax[0], "vol", "By size: three separate lines", "size of the ring (cells)"), (ax[1], "A", "By food inside: one line", "food A inside the ring")):
    for b, c, m, n in ((-.002, "#eb6834", "o", "almost no push"), (-.1, "#6da7ec", "s", "middle push"), (-.2, "#184f95", "^", "strong push")): a.scatter([x[k] for _, p, x in R if p == b], [x["spacing"] for _, p, x in R if p == b], color=c, marker=m, s=52, edgecolor="white", lw=.7, label=n)
    a.set_title(t); a.set_xlabel(l)
ax[0].set_ylabel("time between beats (up = slower)"); ax[0].legend(frameon=False, loc="lower right"); ax[1].invert_xaxis(); ax[1].set_xlabel("food A inside the ring  (less food →)"); plt.tight_layout(); plt.savefig("analysis/why-late.png", dpi=150)
