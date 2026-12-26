"""picture.py -> analysis/pull.png"""
import json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np
from read import H
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 12, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
O, B, G, V = "#eb6834", "#2a78d6", "#52514e", "#b5b3ab"; S = range(226001, 226007); L = lambda k: json.loads((H / "evidence" / f"{k}.json").read_text())["box"]; R = json.loads((H / "result.json").read_text())
f, ax = plt.subplots(2, 2, figsize=(15, 10.5), facecolor="#fcfcfb"); f.subplots_adjust(left=.06, right=.975, top=.83, bottom=.075, hspace=.42, wspace=.17)
for a in ax.flat: a.set_facecolor("#fcfcfb")
t = 4 * np.arange(51, 151); n, m = L("fed_now-226001"), L("fed_avg-226001"); g = lambda r, k: np.array(r[k][51:151])
pk = t[g(n, "Xin").argmax()]
for a, k, h in ((ax[0, 0], "Ain", "① 輪や玉の中の、食べ物の濃さ（箱1）"), (ax[0, 1], "spreadA_in", "② 中へ入る食べ物の、差し引きの流れ（箱1）")):
    a.plot(t, g(n, k), color=O, lw=2.2); a.plot(t, g(m, k), color=B, lw=2.2); a.set_title(h, loc="left", fontsize=14); a.set_xlabel("時刻"); X = g(n, "Xin")
    for q in range(1, 99):
        if X[q] > X[q - 1] and X[q] >= X[q + 1] and X[q] > 1.5 * X.mean(): a.axvline(t[q], color=V, lw=1.2, ls=":")
ax[0, 0].set_ylim(.34, .42); ax[0, 0].text(205, .413, "オレンジ：拍に合わせて引く　青：ならして引く　点線：オレンジの拍", fontsize=11)
ax[0, 1].set_ylim(0, .0145); ax[0, 1].text(205, .0137, "0より下（外へ出ていく）には、一度もならない", fontsize=11)
a = ax[1, 0]; q = R["lines"]["P2"][1]; a.axhspan(.97, 1.03, color="#eceae4", zorder=0); a.axhline(1, color=G, lw=1); a.plot(range(6), q, "o", color=O, ms=11); a.set_ylim(.94, 1.06); a.set_xlim(-.5, 5.5); a.set_xticks(range(6), [f"箱{i + 1}" for i in range(6)]); a.set_title("③ 食べた量の比（拍に合わせて引く ÷ ならして引く）", loc="left", fontsize=14); a.text(-.4, 1.035, "灰色の帯：先に決めた「変わらない」の範囲", fontsize=11)
for i, x in enumerate(q): a.text(i, x - .0085, f"{x:.3f}", ha="center", fontsize=11, color=G)
a = ax[1, 1]
for i, s in enumerate(S): p, w = R["cases"][f"hungry_now-{s}"]["lost_at"], R["cases"][f"hungry_avg-{s}"]["lost_at"]; a.plot([p, w], [i, i], color=V, lw=2, zorder=1); a.plot(p, i, "o", color=O, ms=11); a.plot(w, i, "s", color=B, ms=10)
a.set_yticks(range(6), [f"箱{i + 1}" for i in range(6)]); a.set_ylim(-.6, 5.6); a.set_xlim(200, 1400); a.set_xlabel("輪を失った時刻（箱ごとの中央値）"); a.set_title("④ 飢えた白：拍に合わせて引くほうが、6箱とも先に失った", loc="left", fontsize=14)
f.suptitle("拍は食べ物を引き寄せたが、食べる量は増えず、輪は長生きしなかった", x=.06, y=.965, ha="left", fontsize=20); f.text(.06, .895, "置いたもの：食べ物と化学が引き合う力とその強さ、食べ物、体が壊れること。計算から出たもの：輪、拍、食べ物の動き。破れたあとは触っていない。\n青（ならして引く）は、拍の働きだけを取り出すための比べる相手で、自然の法則ではない。", color=G)
f.savefig(H / "analysis" / "pull.png", dpi=125)
