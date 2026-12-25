"""picture_ways.py -> analysis/ways.png"""
import json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np
from step import H, rises
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 12, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
O, B, G = "#eb6834", "#2a78d6", "#52514e"; o = json.loads((H / "result_ways.json").read_text()); f, (a, b) = plt.subplots(1, 2, figsize=(14, 6), facecolor="#fcfcfb"); f.subplots_adjust(left=.06, right=.97, top=.70, bottom=.13, wspace=.17)
for w, c, n, dy in (("nopush", G, "押す力なし：広がり続ける", 0), ("plain", O, "押す力あり：止まる", 0)): y = o[f"{w}-225717"]["gap_by_beat"]; x = np.arange(1, 1 + len(y)); a.plot(x, y, "o-", color=c, lw=2, ms=8, mec="#fcfcfb", mew=1.5); a.text(8.2 if c == G else 14, 28.5 if c == G else 11, n, ha="right")
a.set_ylim(0, 48); a.set_xlabel("何回目の拍か（時間400から）"); a.set_title("小さい玉が、輪よりどれだけ早く打つか（時間）\n箱225717", loc="left", fontsize=13)
for w, c, in (("nopush", G), ("plain", O)):
    T = [x for x in json.loads((H / "evidence" / f"{w}-225716.json").read_text())["tracks"] if x["end"] == "kept" and x["kind"] == "ball" and np.mean(x["soap"]) < 400]
    for x in T: s = np.diff(rises(x["X"], 400)); b.plot(np.arange(1, 1 + len(s)), s, color=c, lw=1.6)
b.set_ylim(70, 100); b.set_xlabel("何回目の間か"); b.set_title("小さい玉1個ずつの、打つ間隔（時間）\n箱225716。とても大きな玉（間隔 約76）がいる箱", loc="left", fontsize=13); b.text(5.2, 87.2, "押す力あり：速くなったり遅くなったり", ha="center"); b.text(7.5, 73.6, "押す力なし：ずっと同じ", ha="center")
f.suptitle("せっけんを押す力があると、小さい玉の拍は、周りの影響を受けているように見える", x=.06, y=.96, ha="left", fontsize=17); f.text(.06, .86, "先に決めた線では「決められない」。この図の読み方は、結果を見たあとのもの（登録外）。1つの箱ずつ。", color=G); f.savefig(H / "analysis" / "ways.png", dpi=125)
