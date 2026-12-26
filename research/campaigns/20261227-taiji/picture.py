"""picture.py FIELDS -> analysis/taiji.png : one that goes round in a flat cut of a 3D box, one mirror partner in 2D, and the most turned of a white without beat"""
import json, sys
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import turn
H = Path(__file__).resolve().parent; F = Path(sys.argv[1])
def pick(k, hand, key="c0_0"):
    z = np.load(F / f"{k}.npz"); best = None
    for q in [q for q in z.files if q != "t"]:
        f = z[q].astype(float); L = [x for x in turn.tracks(f) if x["R"] == 10 and (hand is None or x["hand"] == hand) and x["share"] >= .8]
        for x in L:
            if best is None or abs(x["turned"]) > abs(best[0]["turned"]): best = (x, f, z["t"])
    return best
f, ax = plt.subplots(3, 6, figsize=(12, 7.1)); W = 20; m = np.hypot(*np.meshgrid(np.arange(-W, W + 1), np.arange(-W, W + 1)))
for r, (n, a) in enumerate((("the beat, 3D (a flat cut)", ("beat-227201", True)), ("the beat, 2D, one of the other hand", ("flat-227201", False)), ("two materials that part, 3D, an example", ("oil-227201", None)))):
    x, F_, t = pick(*a); mid = x["first"] + (x["last"] - x["first"]) // 2; st = 2 if r < 2 else max(1, (x["last"] - x["first"]) // 5); i0 = mid if r < 2 else x["first"]; N = F_.shape[1]
    for c in range(6):
        i = min(i0 + c * st, x["last"]); s = np.roll(F_[i], (N // 2 - x["at"][0], N // 2 - x["at"][1]), (0, 1))[N // 2 - W:N // 2 + W + 1, N // 2 - W:N // 2 + W + 1].T; q = ax[r, c]
        q.imshow(np.where(s > 0, .97, .1), cmap="gray", vmin=0, vmax=1, origin="lower", extent=(-W, W, -W, W)); q.add_patch(plt.Circle((0, 0), x["R"], fill=False, color="#eb6834", lw=2.5)); q.set_xticks([]); q.set_yticks([]); q.set_title(f"time {float(t[i]):.1f}", fontsize=10)
    ax[r, 0].text(-W, W * 1.42, f"{n.replace(chr(10), ' ')}  -  {abs(x['turned']) / 360:.1f} turns in all", fontsize=12); print(a, x["turned"], x["one_way"], x["share"], x["at"])
f.tight_layout(h_pad=2.6); f.savefig(H / "analysis" / "taiji.png", dpi=130)
