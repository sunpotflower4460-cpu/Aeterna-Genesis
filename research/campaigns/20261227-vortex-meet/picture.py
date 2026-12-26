"""picture.py LINES : two scenes of calm-227003 (lines kept outside git) -> analysis/meet.png. Colour = direction in which the line runs along x (red +, blue -): the two sides of a ring have opposite colours."""
import sys
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection
from meet import H, common, lineage
fr = {round(f[0]): f[2] for f in common.read_lines(sys.argv[1]) if 72 <= f[0] <= 260}; N = 96
def at(t): return [c for c in lineage.frame(fr[t]) if c["L"] >= lineage.LMIN]
def draw(ax, cs, c, r, title):
    for q in cs:
        p = q["p"].astype(float); k = 5; e = np.concatenate([p[-k:], p, p[:k]]) if q["kind"] == "ring" else p
        s = np.stack([np.convolve(e[:, a], np.ones(k) / k, "valid") for a in range(3)], 1); d = (s - c + N / 2) % N - N / 2; g = np.stack([d[:-1], d[1:]], 1); ok = (abs(g[:, 0] - g[:, 1]).max(1) < 5) & (abs(d[:-1]) <= r).all(1); v = np.convolve(np.diff(s[:, 0]), np.ones(5) / 5, "same"); 
        ax.add_collection3d(Line3DCollection(g[ok], colors=plt.cm.coolwarm(.5 + .5 * np.clip(v[ok] * 2, -1, 1)), linewidths=2.6))
    ax.set(xlim=(-r, r), ylim=(-r, r), zlim=(-r, r)); ax.set_box_aspect((1, 1, 1)); ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([]); ax.set_title(title, fontsize=11)
mid = lambda p: np.angle(np.exp(2j * np.pi * p / N).mean(0)) * N / 2 / np.pi % N
born = [c for c in at(82) if c["ring"] and abs(c["L"] - 53.5) < .1][0]; c1 = mid(born["p"])
two = sorted([c for c in at(237) if min(abs(c["L"] - 408.8), abs(c["L"] - 856.9)) < .1], key=lambda c: c["L"]); d = two[0]["p"][:, None] - two[1]["p"][None]; d = np.sqrt((((d + N / 2) % N - N / 2) ** 2).sum(2)); c2 = two[0]["p"][np.unravel_index(d.argmin(), d.shape)[0]].astype(float)
f = plt.figure(figsize=(15, 7.6))
for i, t in enumerate((78, 80, 82, 96, 114)): draw(f.add_subplot(2, 5, i + 1, projection="3d"), at(t), c1, 15, f"t = {t}")
for i, t in enumerate((228, 234, 237, 238, 243)): draw(f.add_subplot(2, 5, i + 6, projection="3d"), at(t), c2, 20, f"t = {t}")
f.text(.5, .965, "Born from white, nothing placed. Top: a ring is cut off a long line, then shrinks away. Bottom: two rings meet at one place and join.", ha="center", fontsize=13); f.text(.5, .02, "red / blue: the vortex line runs one way / the other way (opposite turning). Only a small part of the box is shown.", ha="center", fontsize=11)
f.subplots_adjust(0, .05, 1, .92, .0, .08); f.savefig(H / "analysis" / "meet.png", dpi=110)
