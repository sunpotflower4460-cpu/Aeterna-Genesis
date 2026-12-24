"""picture.py -> analysis/flow-food.png (pilots/)"""
import json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; J = lambda k: json.loads((H / "pilots" / f"{k}.json").read_text())
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 11, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
f, (a, b, c) = plt.subplots(1, 3, figsize=(14, 5.8), facecolor="#fcfcfb"); f.subplots_adjust(left=.05, right=.98, top=.72, bottom=.17, wspace=.25); O, B, G = "#eb6834", "#2a78d6", "#52514e"
W = [("near-flow-225701", "前の白", 1), ("slow-flow-225701", "戻りを\n遅く", 1), ("slow-flowfine-225701", "同じ白\n細かい目", 1), ("thinfood-flow-225701", "広がり\nにくく", 1), ("stiff-flow-225701", "両方", 0), ("stiffer-flow-225701", "両方\n(強め)", 0), ("far-flow-225701", "戻りを\nさらに遅く", 0)]
y = [100 * z[:, 3].sum() / z[:, 2].sum() for k, *_ in W for z in [np.array(J(k)["box"])]]; a.bar(range(len(W)), y, .62, color=[B if w[2] else "#b5b3ab" for w in W]); [a.text(i, v + .12, f"{v:.1f}", ha="center", fontsize=10) for i, v in enumerate(y)]; a.axhline(5, color=G, lw=1.2, ls=(0, (4, 3))); a.text(6.4, 5.12, "先に決めた線 5%", ha="right", color=G, fontsize=10); a.set_ylim(0, 6); a.set_xticks(range(len(W)), [w[1] for w in W], fontsize=8.5); a.set_title("流れが運んだ割合（使った食べ物Aの%）\n灰色＝400まで拍がなかった白", loc="left", fontsize=12)
t = np.arange(100, 401, 4)
for k, col, nm, xy in (("slow-flow-225701", B, "液が流れる", (258, 25.4)), ("slow-none-225701", O, "流れない", (366, 21.3))): z = np.array(J(k)["box"]); b.plot(t, 100 * z[:, 2] / z[:, 0], color=col, lw=2); b.text(*xy, nm, color="#0b0b0b"); b.plot(xy[0] - 6, xy[1] + .35, "s", color=col, ms=6)
b.set_ylim(0, 27); b.set_xlabel("時間"); b.set_title("せっけんの量あたりの、食べ物Aの使われ方\n（戻りを遅くした白）", loc="left", fontsize=12); b.text(105, 4, "違いが大きいのは、拍の時だけ", color=G)
for k, col, nm in (("near-flow-225701", O, "拍を打つ白"), ("stiff-flow-225701", B, "拍がなかった白")):
    for j, ls in ((0, "-"), (4, (0, (4, 2)))): D = np.array([x["dye"] for x in J(k)["rings"] if x["fate"] == "kept"]).mean(0)[:, j] * 100; c.plot(t, D, color=col, lw=2, ls=ls)
    c.plot([], [], color=col, lw=4, label=nm)
c.plot([], [], color=G, ls="-", label="仮定：粒どうしの入れ替わりなし"); c.plot([], [], color=G, ls=(0, (4, 2)), label="仮定：入れ替わりがいちばん速い"); c.legend(frameon=False, fontsize=9.5, loc="upper right", bbox_to_anchor=(1.02, 1.02)); c.set_ylim(0, 135); c.set_yticks([0, 50, 100]); c.set_xlabel("時間"); c.set_title("輪に残る、最初のせっけん（%）\n答えは仮定しだい", loc="left", fontsize=12)
f.suptitle("流れは拍の時だけ食べ物を運んだ。全体では、わずかだった", x=.05, y=.96, ha="left", fontsize=17); f.text(.05, .865, "試し計算（ほとんどは1箱ずつ）。本番ではない。違うのは、最初の白の「食べ物の広がりやすさ」と「戻る速さ」と、液が流れるかどうかだけ。", color=G); f.savefig(H / "analysis" / "flow-food.png", dpi=130)
