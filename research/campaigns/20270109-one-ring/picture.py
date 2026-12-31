import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
from scipy import ndimage as nd
from test import rings, SL
from where import bodies
H = Path(__file__).resolve().parent; R = rings("evidence"); B, O, G = "#2a78d6", "#eb6834", "#1baf7a"; ink, mute = "#222", "#777"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#aaa", "text.color": ink, "axes.labelcolor": ink, "xtick.color": mute, "ytick.color": mute, "axes.grid": True, "grid.color": "#eee", "axes.axisbelow": True})
F = plt.figure(figsize=(15, 10.5), facecolor="white"); gs = F.add_gridspec(2, 3, hspace=.36, wspace=.3, top=.88, bottom=.07, left=.06, right=.98)
P = [(next(r for r in R if r["box"] == "b002-229612" and r["i"] == 2), B, "shrinking ring"), (next(r for r in R if r["box"] == "b002-229601" and r["i"] == 5), O, "steady ring"), (next(r for r in R if r["box"] == "b200-229610" and r["i"] == 0), G, "growing ring")]
for j, (k, t) in enumerate((("cells", "Size (cells)"), ("A", "Food A inside"), ("spacing", "Time from beat to beat"))):
    a = F.add_subplot(gs[0, j])
    for r, c, n in P: a.plot(range(1, r["n"] + 1), r["g"][k], color=c, lw=2, label=n)
    a.set_title(t, loc="left", fontweight="bold"); a.set_xlabel("beat number")
    if j == 0: a.legend(frameon=False)
    if j == 2: a.text(.02, .02, "lower = faster beat", transform=a.transAxes, color=mute)
a = F.add_subplot(gs[1, 0]); x = np.array([-.006, .016]); a.plot(x, SL * x, color="#999", lw=2, zorder=1)
for q, c, n in ((lambda r: r["dA"] >= .003, B, "shrinking rings"), (lambda r: abs(r["dA"]) < .003, O, "steady / little changed"), (lambda r: r["dA"] <= -.003, G, "growing rings")):
    s = [r for r in R if q(r)]; a.scatter([r["dA"] for r in s], [r["dT"] for r in s], s=46, color=c, edgecolor="white", lw=1, label="%s (%d)" % (n, len(s)), zorder=2)
a.set_title("Every ring: change of food and of beat", loc="left", fontweight="bold"); a.set_xlabel("change of food A inside"); a.set_ylabel("change of time from beat to beat"); a.legend(frameon=False, loc="upper right", fontsize=10); a.text(.03, .04, "grey line: fixed before, from\nother rings in another soap", transform=a.transAxes, color=mute)
s = np.load(H / "evidence/b002-229612.npz")["soap"]; m = s[-1] > 100
# centre the box on the shut-in water (periodic roll), then cut through it
l, n = nd.label(~m); c = [np.round(q).astype(int) for q in (np.angle(np.exp(2j * np.pi * np.argwhere(l == i) / 48).mean(0)) * 48 / 2 / np.pi % 48 for i in range(1, n + 1) if 300 < (l == i).sum() < 5000)]
if not c: # shut-in water crosses the wall of the box
    for sh in np.ndindex(2, 2, 2):
        o = np.array(sh) * 24; l, n = nd.label(~np.roll(m, tuple(o), (0, 1, 2))); c = [np.round(np.argwhere(l == i).mean(0)).astype(int) - o for i in range(1, n + 1) if 300 < (l == i).sum() < 5000]
        if c: break
q0, q1 = (np.roll(s[k], tuple(24 - c[0]), (0, 1, 2)) for k in (0, -1))
def opening(ax, i): # is the inside joined to the outside water in this cut of the first film?
    v = nd.label(~(np.take(q0, i, ax) > 100))[0]; return v[24, 24] > 0 and v[24, 24] == v[24, 1]
ax_, cut = min(((ax, i) for ax in range(3) for i in range(16, 33) if opening(ax, i)), key=lambda z: abs(z[1] - 24)); print("cut", ax_, cut)
for j, (q, t) in enumerate(((q0, "t = 400: still an open cup"), (q1, "t = 2200: closed, hollow bag"))):
    a = F.add_subplot(gs[1, 1 + j]); a.imshow(np.take(q, cut, ax_), cmap="Blues", vmin=0, vmax=230); a.set_title(t, loc="left", fontweight="bold"); a.set_xticks([]); a.set_yticks([]); a.grid(False); a.set_xlabel("one cut through one box: dark = soap, light = water")
F.suptitle("One ring, followed in time: when its shape changes, its own beat changes with it", x=.06, ha="left", fontsize=17, fontweight="bold", y=.97); F.text(.06, .925, "Nothing is touched after t = 0. 24 boxes, 12 whites, 100 rings. The rings shrink because a big body in the same box takes the soap.", color=mute, fontsize=12)
F.savefig(H / "one-ring.png", dpi=130)
