"""picture_beat.py -> analysis/beat.png (pilots/B1.*, uniform.py). Prints the foods inside the rings against the local edge B = 1 + A^2."""
import json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from uniform import *
from pathlib import Path
H = Path(__file__).resolve().parent; J = lambda k: json.loads((H / "pilots" / f"{k}-225701.json").read_text())
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 11, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
f, (a, b, c) = plt.subplots(1, 3, figsize=(14, 5.7), facecolor="#fcfcfb", width_ratios=(1.5, 1, 1.2)); f.subplots_adjust(left=.05, right=.98, top=.72, bottom=.13, wspace=.22); O, B, G = "#eb6834", "#2a78d6", "#52514e"; t = np.arange(400, 801, 4)
R = J("B1.9-flow"); ring = next(x for x in R["tracks"] if x["kind"] == "ring"); ball = next(x for x in R["tracks"] if x["kind"] == "ball")
E = solve_ivp(lambda s, z: law(z, .04, 1.9), (0, 8000), [1.1, 1.9, 1, 1.9], t_eval=np.arange(7400, 7801, 4), rtol=1e-8, atol=1e-10).y[0]
for y, col, nm, h in ((ring["X"], O, "せっけんの輪", 1.0), (ball["X"], B, "せっけんの玉", .3), (E, G, "均一な白（別に計算）", 1.08)): a.plot(t, y, color=col, lw=2)
a.set_ylim(0, 1.25); a.set_xlabel("時間"); a.set_title("化学（X）の動き。食べ物Bの濃さ1.9", loc="left", fontsize=12)
for x, y, col, nm in ((410, 1.12, G, "均一な白（時間7400〜7800の計算）"), (410, .2, O, "せっけんの輪"), (560, .2, B, "せっけんの玉")): a.plot(x, y + .018, "s", color=col, ms=6); a.text(x + 7, y, nm)
xs = [1.3, 1.5, 1.7, 1.8, 1.9]
for kind, col, nm in (("ring", O, "輪"), ("ball", B, "玉")): y = [100 * np.mean([np.ptp(x["X"][-25:]) / np.mean(x["X"][-25:]) for q in ("flow", "none") for x in J(f"B{v}-{q}")["tracks"] if x["kind"] == kind and x["end"] == "kept"]) for v in xs]; b.plot(xs, y, "o-", color=col, lw=2, ms=8, mec="#fcfcfb", mew=1.5); b.text(1.885, y[-1] + 2, nm, ha="right"); print(kind, dict(zip(xs, np.round(y, 1))))
b.set_ylim(-3, 105); b.set_xticks(xs); b.set_xlabel("食べ物Bの濃さ（均一な白が打つのは2から）"); b.set_title("最後の100時間の、揺れの大きさ（%）\n1.8は、だんだん弱まっている途中", loc="left", fontsize=12)
T = np.arange(100, 801, 4)
for x in R["rings"]: s = np.array(x["log"])[:, 0]; c.plot(T, s, color=O, lw=1.6)
c.set_ylim(0, 1900); c.set_xlabel("時間"); c.set_title("5個の輪の、せっけんの量（濃さ1.9、流れあり）\n全部残り、拍ごとに約3%だけ伸び縮み", loc="left", fontsize=12)
f.suptitle("均一なら打たない化学が、せっけんの中で、自分から拍を打ち始めた", x=.05, y=.96, ha="left", fontsize=17); f.text(.05, .865, "試し計算（1箱）。拍は置いていない。流れがなくても同じだったので、「流れが拍になった」のではない。", color=G); f.savefig(H / "analysis" / "beat.png", dpi=130)
for v in xs: L = np.concatenate([np.array(x["log"])[75:, 11:13] for x in J(f"B{v}-flow")["rings"]]); print("B0", v, "in the rings: mean A %.3f, mean B %.3f, edge 1+A^2 = %.3f" % (*L.mean(0), 1 + L[:, 0].mean() ** 2))
