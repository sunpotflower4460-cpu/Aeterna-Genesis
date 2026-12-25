"""picture.py -> analysis/in-step.png"""
import json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np
from step import H
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 12, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
O, B, G = "#eb6834", "#2a78d6", "#52514e"; o = json.loads((H / "result.json").read_text()); r = json.loads((H / "after.json").read_text())["balls against rings"][-1]
f, (a, b) = plt.subplots(1, 2, figsize=(14, 5.8), facecolor="#fcfcfb"); f.subplots_adjust(left=.06, right=.97, top=.70, bottom=.13, wspace=.17); g = o["gap_by_beat"]; x = np.arange(2, 2 + len(g["same"]))
for y, c, n in ((g["other"], G, "別々の箱の輪どうし"), (g["same"], O, "同じ箱の輪どうし")): a.plot(x, y, "o-", color=c, lw=2, ms=8, mec="#fcfcfb", mew=1.5); a.text(x[-1] - .1, y[-1] + (.45 if c == O else -1.9), n, ha="right" if c == O else "left", ) if c == O else a.text(x[-2] - .15, y[-2] + .5, n, ha="right")
a.set_ylim(0, 10.5); a.set_xlabel("何回目の拍か"); a.set_title("輪どうしの、打つ時刻のずれ（時間）\n新しい5箱、流れあり・なし。34個の輪", loc="left", fontsize=13)
y = r["balls_ahead_by"]; x = np.arange(1, 1 + len(y)); b.plot(x, y, "o-", color=B, lw=2, ms=8, mec="#fcfcfb", mew=1.5); b.set_ylim(0, 24)
d = (y[1] - y[0]); b.plot(x[:9], y[0] + d * (x[:9] - 1), color=G, lw=1.5, ls=(0, (4, 3))); b.text(7.6, 21.3, "最初の広がり方のままなら", ha="right", color=G); b.text(14, 10.3, "記録。広がりが止まっていく", ha="right"); b.set_xlabel("何回目の拍か（時間400から）"); b.set_title("小さい玉が、輪よりどれだけ早く打つか（時間）\n時間1600までの1箱。登録外の見直し", loc="left", fontsize=13)
f.suptitle("同じ箱の輪は、ずれが広がらない。合わせ合いかどうかは、まだ決められない", x=.06, y=.96, ha="left", fontsize=18); f.text(.06, .86, "同じ箱の輪は大きさも周りの条件も似ているので、ずれが広がらないだけでは「合わせている」とは言えない。", color=G); f.savefig(H / "analysis" / "in-step.png", dpi=125)
