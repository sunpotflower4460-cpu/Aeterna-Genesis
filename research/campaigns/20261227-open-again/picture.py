"""picture.py -> analysis/limit.png : every shut of the new boxes, by the size of the ring when its hole shut"""
import json
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from read import H, BEAT, shuts, cut
K = {g: [] for g in BEAT}
for f in sorted((H / "evidence").glob("*.json")): g = f.stem.rsplit("-", 1)[0]; K[g] += [s for s in shuts(json.loads(f.read_text()), BEAT[g]) if s["out"]]
rows = (("ti .30  (slow beat, soap made)", "h3"), ("ti .30  (fast beat, little food)", "e3"), ("ti .35  (slow beat, soap made)", "h35"), ("ti .40  (slow beat)", "n4"), ("ti .40  (fast beat, plenty of food)", "f4")); rng = np.random.default_rng(1)
f, ax = plt.subplots(figsize=(11, 5)); lim = ((-.4, 1.4, K["h3"] + K["e3"]), (1.6, 2.4, K["h35"]), (2.6, 4.4, K["n4"] + K["f4"]))
for a, b, S in lim: c = cut(S)[0]; ax.plot([c, c], [a, b], color="#52514e", lw=2, zorder=1); ax.text(c, a - .04, f"limit {c:.0f}", ha="center", va="bottom", fontsize=10, color="#0b0b0b")
for y, (n, g) in enumerate(rows):
    for o, c, m, l in (("open", "#2a78d6", "o", "the hole opened again"), ("shut", "#eb6834", "X", "it stayed shut")): L = [s["size"] for s in K[g] if s["out"] == o and s["size"] < 1200]; ax.scatter(L, y + rng.uniform(-.17, .17, len(L)), color=c, marker=m, s=62, edgecolor="#fcfcfb", linewidth=1, zorder=3, label=l if y == 0 else None)
ax.set_yticks(range(5), [n for n, _ in rows], fontsize=11); ax.set_ylim(4.6, -.75); ax.set_xlabel("size of the ring (cells) at the moment its hole shut", fontsize=11); ax.grid(axis="x", color="#e1e0d9"); ax.set_axisbelow(True); [ax.spines[s].set_visible(False) for s in ("top", "right", "left")]; ax.tick_params(axis="y", length=0)
ax.legend(loc="lower right", frameon=False, fontsize=11); ax.set_title("Large rings open again, small ones do not; ti moves the limit", loc="left", fontsize=13); f.text(.99, .01, "34 new boxes. One shut at 2126 cells (ti .35, stayed shut) lies outside the picture.", ha="right", fontsize=9, color="#52514e"); f.tight_layout(rect=(0, .03, 1, 1)); f.savefig(H / "analysis" / "limit.png", dpi=130)
