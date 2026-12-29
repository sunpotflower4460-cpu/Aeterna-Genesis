"""picture.py BASE_DIR -> analysis/laws.png : length of every round ring living >= 100 units"""
import sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from after import one
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 12, "axes.titlelocation": "left"}); B, O, G = "#2a78d6", "#eb6834", "#52514e"
if __name__ == "__main__":
    F = [f for d in (sys.argv[1], "evidence") for f in sorted(Path(d).glob("*.npz")) if f.stem not in ("A-228900", "A-228901")]
    with ProcessPoolExecutor(4) as ex: X = list(ex.map(one, F))
    f, ax = plt.subplots(1, 3, figsize=(16, 6), sharey=True)
    for a, k, nm in zip(ax, ((.5, -1.), (0., -1.5), (1., -.4)), ("Earlier law (b .5, c -1.0)", "Law B (b 0, c -1.5)", "Law A (b 1.0, c -0.4)")):
        n = sum(x[:2] == k for x in X); R = [S for x in X if x[:2] == k for S in x[3] if np.nanmedian(S[:, 3]) >= .6]
        for S in R: big = S[-1, 0] >= 1795 and S[-1, 0] - S[0, 0] >= 600; a.plot(S[:, 0], S[:, 1], color=O if big else B, lw=2.4 if big else 1, alpha=1 if big else .45)
        a.axhline(402, color=G, lw=1, ls="--"); a.set_title(f"{nm}: {n} boxes, {len(R)} rings"); a.set_yscale("log"); a.set_yticks([30, 60, 120, 250, 500, 1000, 2000], ["30", "60", "120", "250", "500", "1000", "2000"]); a.minorticks_off(); a.set_xlabel("time"); a.set_xlim(100, 1810)
        a.plot([], [], color=O, lw=2.4, label="lived 600 or more, still there at 1800"); a.plot([], [], color=B, lw=1, label="other rings")
    ax[0].text(1800, 415, "a circle as wide as the box", color=G, ha="right", bbox=dict(fc="white", ec="none", pad=1, alpha=.85)); ax[0].set_ylabel("length of the ring (cells)"); ax[2].legend(frameon=False, loc="lower right"); plt.tight_layout(); plt.savefig("analysis/laws.png", dpi=125)
