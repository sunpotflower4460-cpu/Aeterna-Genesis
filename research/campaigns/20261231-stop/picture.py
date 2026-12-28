"""picture.py -> analysis/stop.png"""
import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from read import *
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "grid.color": "#e1e0d9", "axes.titlesize": 12.5, "axes.titlelocation": "left"}); B, O, N = "#2a78d6", "#eb6834", "#b5b3ac"
f = plt.figure(figsize=(15, 9.6)); V = np.load(H / "pilots" / "twin-5.npz")["rows"].astype(float); c0 = None; ref = None
for j, t in enumerate((900, 1040, 1180)):
    a = f.add_subplot(2, 3, j + 1); v = V[(V[:, 1] == t) & (V[:, 2] == 1)]; v = v[v[:, 3] == v[:, 3].max()]; p = v[:, 4:7]; p = p[0] + (p - p[0] + 64) % 128 - 64; c = p.mean(0) if ref is None else ref + (p.mean(0) - ref + 64) % 128 - 64; p = p + 128 * np.round((c - p.mean(0)) / 128); ref = c
    c0 = c
    if j == 0: ax = np.linalg.svd(p - c, full_matrices=False)[2]
    q = (p - c0) @ ax[:2].T; s = v[:, 7] >= HI; l = v[:, 7] <= LO; m = ~s & ~l
    for k, col, nm in ((s, O, "sends waves"), (m, "#f3c1a5", "weak"), (l, B, "silent")): a.scatter(*q[k].T, s=95, color=col, edgecolors="white", linewidths=1.2, label=nm, zorder=3)
    a.set_aspect("equal"); a.set_xlim(-48, 48); a.set_ylim(-48, 48); a.set_xticks([]); a.set_yticks([]); [a.spines[k].set_visible(False) for k in a.spines]; a.set_title(f"One ring, centred, time {t}: silent {100 * l.mean():.0f} %")
    if j == 0: a.legend(frameon=False, loc="center")
a = f.add_subplot(2, 3, 4); lab, y, n_ = [], [], []
for r in (H / "analysis" / "look.txt").read_text().splitlines():
    if r.strip().startswith("wall  "):
        for z in r.split("wall", 1)[1].strip().split("  "): k, r2 = z.split(": "); lab.append(k); y.append(100 * float(r2.split(" (")[0]))
lab[-1] = "25+"; a.bar(range(len(y)), y, color=B, width=.7); [a.text(i, v + .15, f"{v:.1f}", ha="center") for i, v in enumerate(y)]; a.set_xticks(range(len(y)), lab); a.set_xlabel("distance to the wall (cells)"); a.set_ylabel("% that begin to stop within 50 time units"); a.set_title("Only points with a near wall stop"); a.set_ylim(0, 11)
a = f.add_subplot(2, 3, 5); D = [b for b in json.loads((H / "analysis" / "test_evidence.json").read_text())["boxes"].values() if b["stops"] >= 5]
for b in D: a.plot([0, 1], [100 * b["beat_near_control"], 100 * b["beat_stop"]], color=N, lw=1.2, zorder=1)
a.scatter([0] * len(D), [100 * b["beat_near_control"] for b in D], s=60, color=N, edgecolors="white", zorder=3); a.scatter([1] * len(D), [100 * b["beat_stop"] for b in D], s=60, color=O, edgecolors="white", zorder=3); a.axhline(0, color="#52514e", lw=1); a.set_xlim(-.4, 1.4); a.set_xticks([0, 1], ["wall near,\ngoes on sending", "will stop"]); a.set_ylabel("beat against the free lines\n(x .01 radian per unit; above 0 = faster)"); a.set_title("The ones that stop beat a little faster (15 boxes)")
a = f.add_subplot(2, 3, 6); K = np.arange(-24, 13); W, X = [], []
for g in sorted((H / "evidence").glob("*.npz")):
    for k, v, b, c in events(tracks(np.load(g)["rows"].astype(float))):
        if k == "stop" and v[b, 1] >= 150: i = b + K; ok = (i >= 0) & (i < len(v)); z = np.full(len(K), np.nan); z[ok] = v[i[ok], 7]; W.append(z)
W = np.array(W); q = np.nanpercentile(W, (25, 50, 75), axis=0); a.fill_between(5 * K, q[0], q[2], color=O, alpha=.18, lw=0); a.plot(5 * K, q[1], color=O, lw=2.4); a.axhline(.47, color="#52514e", lw=1, ls="--"); a.text(-118, .482, "points free of walls", color="#52514e"); a.set_ylim(0, .55); a.set_xlabel("time before and after it begins to stop"); a.set_ylabel("strength of the waves sent out"); a.set_title(f"Weaker long before ({len(W)} stops; band: middle half)")
plt.tight_layout(); plt.savefig(H / "analysis" / "stop.png", dpi=125)
