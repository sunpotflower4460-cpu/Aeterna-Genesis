"""picture_follow.py -> analysis/follow.png"""
import json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np
from ways import H, box
from follow import sets, dev, ph
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 12, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
O, B, G = "#eb6834", "#2a78d6", "#52514e"; f, (a, b) = plt.subplots(1, 2, figsize=(14, 6), facecolor="#fcfcfb"); f.subplots_adjust(left=.06, right=.97, top=.70, bottom=.13, wspace=.2)
for w, S, c in (("plain", (225718, 225719, 225720, 225723), O), ("nopush", (225718, 225719, 225720, 225721), G)):
    for s in S: y = box(json.loads((H / "evidence" / f"{w}-{s}.json").read_text()))["gap_by_beat"]; a.plot(np.arange(1, 1 + len(y)), y, "-", color=c, lw=2)
a.text(9, 36, "押す力なし：広がり続ける（4箱）", ha="right"); a.text(14, 7.5, "押す力あり・大玉なし：12〜14で止まる（4箱）", ha="right"); a.set_ylim(0, 45); a.set_xlabel("何回目の拍か（時間400から）"); a.set_title("小さい玉が、輪よりどれだけ早く打つか（時間）", loc="left", fontsize=13)
for s, c in ((225721, B), (225722, O)):
    q = sets(H / "evidence" / f"plain-{s}.json"); x = np.concatenate([ph(k, q["big"]) for k in q["small"]]); y = np.concatenate([dev(k) for k in q["small"]]); b.plot(x, y, "o", color=c, ms=8, mec="#fcfcfb", mew=1, label=f"新しい箱 {s}")
    print(s, "start phase %.2f; longest spacing starts at t =" % ph(q["small"][0], q["big"])[0], [round(float(k[np.argmax(dev(k))])) for k in q["small"]])
q = sets(H / "evidence" / "plain-225716.json"); print(225716, "start phase %.2f" % ph(q["small"][0], q["big"])[0], [round(float(k[np.argmax(dev(k))])) for k in q["small"]])
b.axvline(.488, color=G, lw=1, ls="--"); b.text(.5, 14, "前の箱で決めておいた場所", color=G); b.axhline(0, color="#b5b3ab", lw=1); b.set_ylim(-8, 17); b.set_xlim(0, 1); b.legend(frameon=False, loc="upper left"); b.set_xlabel("大玉の拍のどこで、小さい玉が打ったか（0＝大玉が打った時、1＝次）"); b.set_title("小さい玉の次の間隔は、ふだんよりどれだけ長いか（時間）", loc="left", fontsize=13)
f.suptitle("小さい玉がいつ打つかは、周りの拍に左右されている", x=.06, y=.96, ha="left", fontsize=17); f.text(.06, .86, "判定は、計算の前に決めた線による。左：もとの白は大玉がいない箱、押す力0は大玉がいる3箱を含む。右：大玉がいる2箱、点1つ＝小さい玉の間隔1つ。", color=G); f.savefig(H / "analysis" / "follow.png", dpi=125)
