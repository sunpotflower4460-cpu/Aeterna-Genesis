"""picture.py -> analysis/wide.png"""
import json, sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
H = Path(__file__).resolve().parent; D = {f.stem: json.loads(f.read_text()) for f in sorted((H / "evidence").glob("*.json"))}
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#e1e0d9", "axes.titlesize": 13, "axes.titlelocation": "left"}); B, O, G, N = "#2a78d6", "#eb6834", "#1baf7a", "#898781"
f, x = plt.subplots(2, 2, figsize=(14, 9.6)); top = lambda o: max(o["rings"], key=lambda r: len(r["L"]))
a = x[0, 0]
for i in range(1, 9):
    r = top(D[f"twin-{i}"]); t = r["t0"] + np.arange(len(r["L"])); s = r["end"] == "still there"; a.plot(t, r["L"], color=B if s else N, lw=2 if s else 1.2, label=("still there at 2000 (3)" if s and i == 2 else "ended before (5)" if i == 1 else None))
a.set_title("Eight twins: the same white, changed by 1 part in 100,000"); a.set_ylabel("length of the longest-lived ring (cells)"); a.set_xlabel("time"); a.legend(frameon=False, loc="upper left"); a.set_ylim(0, 640); a.set_xlim(0, 2020)
a = x[0, 1]
for y, (g, c, l) in enumerate((("wide", G, "wide box (8)"), ("narrow", B, "box as before,\nnew whites (12)"), ("twin", O, "twins (8)"))):
    X = [top(o) for k, o in D.items() if k.startswith(g)]; j = np.linspace(-.28, .28, len(X)); L = [len(r["L"]) for r in X]; q = [r["end"] == "still there" for r in X]; a.scatter(L, y + j, s=60, facecolors=[c if not e else "white" for e in q], edgecolors=c, linewidths=2, zorder=3)
a.axvline(600, color="#52514e", lw=1.2); a.text(612, 2.42, "line set before: 600", color="#52514e", fontsize=10); a.set_yticks(range(3), ["wide box (8)", "box as before,\nnew whites (12)", "twins (8)"]); a.set_ylim(-.5, 2.6); a.set_xlim(0, 1900); a.grid(axis="x", color="#e1e0d9"); a.grid(axis="y", visible=False); a.set_title("Longest life of one ring in each box"); a.set_xlabel("time one ring lived (open circle: still there at the end)")
a = x[1, 0]; r = top(D["twin-5"]); t = r["t0"] + 5 * np.arange(len(r["ok"])); s = lambda v: np.convolve(np.pad(v, 2, "edge"), np.ones(5) / 5, "valid"); a.plot(t, 100 * s(r["ok"]), color=O, lw=2.4, label="cuts that show a taiji (%)"); a.plot(t, 100 * s(np.abs(r["out"])) / .5, color=B, lw=2.4, label="waves the ring sends out\n(100 = .5 radian per unit)"); a.set_title("One ring (twin 5): both fade together"); a.set_xlabel("time"); a.set_ylim(0, 135); a.legend(frameon=False, loc="upper right")
a = x[1, 1]; e = [(0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1.01)]; P = {k: [[] for _ in e] for k in ("out", "over")}
for o in D.values():
    for r in o["rings"]:
        if len(r["L"]) < 100: continue
        q = np.array(r["ok"])
        for i, (l, h) in enumerate(e):
            m = (q >= l) & (q < h)
            if m.sum() >= 3: [P[k][i].append(np.median(np.abs(np.array(r[k])[m]))) for k in P]
for k, c, l in (("out", B, "waves the ring itself sends out"), ("over", N, "waves of others passing over")): v = [np.percentile(p, (25, 50, 75)) for p in P[k]]; v = np.array(v); a.fill_between(range(5), v[:, 0], v[:, 2], color=c, alpha=.15, lw=0); a.plot(range(5), v[:, 1], "o-", color=c, lw=2.4, ms=8, label=l)
a.set_xticks(range(5), ["0-20 %", "20-40", "40-60", "60-80", "80-100"]); a.set_xlabel("cuts that show a taiji"); a.set_ylabel("phase change (radians per unit)"); a.set_ylim(0, .56); a.legend(frameon=False, loc="upper left"); a.set_title("All rings that lived 100 or more (band: middle half)")
plt.tight_layout(); plt.savefig(H / "analysis" / "wide.png", dpi=130)
