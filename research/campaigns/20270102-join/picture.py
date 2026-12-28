"""picture.py -> analysis/join.png"""
from test import back   # before join, which puts other folders first
import numpy as np, matplotlib, join; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from join import H
join.Box.patch.__defaults__ = (100,); plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 12.5, "axes.titlelocation": "left"}); B, O, G = "#2a78d6", "#eb6834", "#52514e"
if __name__ == "__main__":
    f, ax = plt.subplots(1, 2, figsize=(14, 6.4), sharey=True)
    for a, D, nm in ((ax[0], ["../20261231-stop/evidence", "../20270101-again/evidence"], "Old 32 boxes, where I got the clue"), (ax[1], ["evidence"], "New 32 boxes, the test")):
        J = [r for d in D for r in join.load(d) if r["end"] == "bigger" and len(r.get("o", ()))]; J.sort(key=lambda r: back(r["o"]) is not None); k = sum(back(r["o"]) is not None for r in J)
        for r in J:
            o = r["o"]; b = back(o) is not None; t = np.r_[0, 5 * np.arange(1, len(o) + 1)]; y = 100 * np.r_[0, np.where(o[:, 0] >= 3, o[:, 1], np.nan)]; a.plot(t, y, color=O if b else B, lw=1.8, alpha=.85 if b else .6)
        a.axhline(25, color=G, lw=1, ls="--"); a.text(498, 26, "a quarter", color=G, ha="right"); a.plot([], [], color=O, lw=2, label=f"waves came back ({k})"); a.plot([], [], color=B, lw=2, label=f"did not ({len(J) - k})"); a.legend(frameon=False, loc="upper left"); a.set_xlabel("time after the silent ring joined another line"); a.set_title(f"{nm}: {k} of {len(J)}"); a.set_ylim(-1, 104); a.set_xlim(0, 500)
    ax[0].set_ylabel("% of the former ring that sends waves"); plt.tight_layout(); plt.savefig(H / "analysis" / "join.png", dpi=125)
