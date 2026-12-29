"""picture.py BASE_DIR -> analysis/between.png : every ring while it fits in the box, stretches >= 100 units"""
import sys, warnings, numpy as np, matplotlib; warnings.filterwarnings("ignore"); matplotlib.use("Agg"); import matplotlib.pyplot as plt
import held
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 12, "axes.titlelocation": "left"})
C = {"calm": "#2a78d6", "fell": "#eb6834"}
if __name__ == "__main__":
    K = held.load([sys.argv[1], "../20270103-laws/evidence", "evidence"]); f, ax = plt.subplots(1, 4, figsize=(18, 5.6), sharey=True)
    for a, (k, nm) in zip(ax, (((1., -.4), "calm: b 1.0, c -0.4"), ((1., -.45), "M: b 1.0, c -0.45"), ((.5, -.95), "N: b 0.5, c -0.95"), ((.5, -1.), "restless: b 0.5, c -1.0"))):
        R = [r for _, x, _ in K[k] for r in x if r["life"] >= 100]
        for r in R: a.plot([0, r["life"]], [r["L0"], r["L1"]], color=C["fell" if r["fell"] else "calm"], lw=1.2, alpha=.6, marker="o", ms=3.5, markevery=[1])
        g = [y for _, x, _ in K[k] for r in x for y in r["grow"]]; a.set_title(f"{nm}\n{len(K[k])} boxes, {len(R)} rings, {sum(r['fell'] for r in R)} fell silent\ngrowing in {100 * np.mean(g):.0f} % of the time"); a.set_xlabel("time the ring was followed"); a.set_ylim(0, 480); a.set_xlim(0, 1100)
    ax[0].set_ylabel("length of the ring: first -> last (cells)"); ax[3].plot([], [], color=C["calm"], marker="o", ms=4, label="never silent"); ax[3].plot([], [], color=C["fell"], marker="o", ms=4, label="fell silent"); ax[3].legend(frameon=False, loc="upper right"); plt.tight_layout(); plt.savefig("analysis/between.png", dpi=120)
