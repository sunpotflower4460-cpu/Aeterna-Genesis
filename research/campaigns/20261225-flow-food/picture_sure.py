"""picture_sure.py -> analysis/sure.png"""
import json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np
from read_sure import H, J, BOX, pieces
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 11, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
O, B, G, Q = "#eb6834", "#2a78d6", "#52514e", "#1baf7a"; f = plt.figure(figsize=(14, 9), facecolor="#fcfcfb"); g = f.add_gridspec(2, 2, left=.075, right=.98, top=.83, bottom=.075, hspace=.42, wspace=.2, width_ratios=(1.25, 1)); a = f.add_subplot(g[0, :]); b = f.add_subplot(g[1, 0]); c = f.add_subplot(g[1, 1])
L = J("long-flow-225701"); t = np.arange(400, 1601, 4)
for x in pieces(L, "ring"): a.plot(t, x["X"], color=O, lw=1.4)
a.set_ylim(0, 1.05); a.set_xlabel("時間"); a.set_title("時間1600まで：5個の輪の化学（X）。14回の拍が、ほとんど弱まらずに続いた", loc="left", fontsize=12.5)
rows = [(f"新しい箱{i + 1}", f"flow-{s}", f"none-{s}") for i, s in enumerate(BOX)] + [("細かい目", "fine-flow-225701", None)]
for i, (nm, u, v) in enumerate(rows):
    for k, dy, col, fill in ((u, .13, O, O), (v, -.13, O, "#fcfcfb")):
        if k:
            p = np.array([np.diff(x["beat"]["at"]).mean() for x in pieces(J(k), "ring") if x["beat"]["beats"]]); b.scatter(p, i + dy + np.linspace(-.07, .07, len(p)) * (len(p) > 1), s=62, facecolor=fill, edgecolor=O, lw=1.5)
b.set_yticks(range(6), [r[0] for r in rows]); b.invert_yaxis(); b.set_xlim(60, 110); b.set_xlabel("拍の間隔（時間）。点1つが輪1個"); b.set_title("どの箱でも、およそ87時間ごと\n塗りつぶし＝流れあり、白抜き＝流れなし", loc="left", fontsize=12.5)
T = np.arange(100, 1601, 4); D = np.array([x["dye"] for x in L["rings"]]).mean(0) * 100
for j, col, nm, dy in ((0, G, "粒は入れ替わらない", 5), (1, B, "ゆっくり入れ替わる", -8), (4, Q, "速く入れ替わる", 5)): c.plot(T, D[:, j], color=col, lw=2)
for x, y, col, nm in ((760, 92, G, "粒どうしは入れ替わらない、と仮定"), (760, 83, B, "ゆっくり入れ替わる、と仮定"), (760, 74, Q, "速く入れ替わる、と仮定")): c.plot(x, y + 1.5, "s", color=col, ms=7); c.text(x + 30, y, nm)
c.axhline(10, color="#b5b3ab", lw=1, ls=(0, (4, 3))); c.set_ylim(0, 103); c.set_xlabel("時間"); c.set_title("輪に残る、最初のせっけん（%、5個の平均）\n答えが仮定しだいなので「入れ替わった」とは言わない", loc="left", fontsize=12.5)
f.suptitle("せっけんの輪の、自分で生まれた拍：確かめの線をすべて通った", x=.075, y=.965, ha="left", fontsize=18); f.text(.075, .9, "新しい5箱（流れあり・なし）、細かい目、時間1600まで。流れがなくても同じなので、流れから生まれた拍ではない。", color=G); f.savefig(H / "analysis" / "sure.png", dpi=125)
