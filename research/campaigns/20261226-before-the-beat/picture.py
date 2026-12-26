"""picture.py -> analysis/before.png"""
import json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import find_peaks
from phase import H
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 12, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
O, B, G, V = "#eb6834", "#2a78d6", "#52514e", "#b5b3ab"; S = range(226101, 226107); R = json.loads((H / "result.json").read_text())["cases"]; d = np.load(H / "analysis" / "ring_shape.npz")
f, ax = plt.subplots(2, 2, figsize=(15, 11), facecolor="#fcfcfb"); f.subplots_adjust(left=.06, right=.975, top=.84, bottom=.07, hspace=.36, wspace=.15)
for a in ax.flat: a.set_facecolor("#fcfcfb")
a = ax[0, 0]; x, y = d["both"], d["steady"]; a.plot(x[:, 0], x[:, 4], color=O, lw=2.2); a.plot(y[:, 0], y[:, 4], color=B, lw=2.2); X = np.nan_to_num(x[:, 3])
for i in find_peaks(np.r_[0, X, 0], prominence=.3 * X.mean())[0] - 1: a.axvline(x[i, 0], color=V, lw=1.4, ls=":")
a.set_ylim(-.05, 2.6); a.set_xlabel("時刻"); a.set_title("① 穴の半径（昔の箱225801の輪1つ）", loc="left", fontsize=14); a.text(205, 2.42, "オレンジ：拍がそのまま押す　青：押す力をならす　点線：オレンジの拍", fontsize=11)
for a, g, c, h in ((ax[0, 1], "full", O, "② 拍がそのまま押す：穴がふさがっていた時間"), (ax[1, 1], "steady", B, "④ 押す力をならす：穴がふさがっていた時間")):
    y, tick = 0, []
    for i, s in enumerate(S):
        E = R[f"{g}-{s}"]; y0 = y
        for q, e in zip(E["shuts"], E["ends"]):
            if e[0] == "joined": continue
            a.plot([200, 1400], [y, y], color="#e3e0d8", lw=1.5, zorder=1); a.hlines([y] * len(q), [t for t, _ in q], [t + n for t, n in q], color=c, lw=7, zorder=2); y += 1
        tick.append((y0 + y - 1) / 2); y += .9
    a.set_yticks(tick, [f"箱{i + 1}" for i in range(6)]); a.set_ylim(y, -1); a.set_xlim(200, 1400); a.set_xlabel("時刻（細い線1本が輪1つ。太いところでふさがっている）"); a.set_title(h, loc="left", fontsize=14)
a = ax[1, 0]
for i, s in enumerate(S): p, w = 100 * R[f"full-{s}"]["dip"], 100 * R[f"steady-{s}"]["dip"]; a.plot([i, i], [p, w], color=V, lw=2, zorder=1); a.plot(i, p, "o", color=O, ms=11); a.plot(i, w, "s", color=B, ms=10)
a.axhline(0, color=G, lw=1); a.set_xticks(range(6), [f"箱{i + 1}" for i in range(6)]); a.set_ylim(-10, 10); a.set_ylabel("変化（%）"); a.set_title("③ 拍の直前に、輪の体がどれだけ増減するか", loc="left", fontsize=14)
f.suptitle("拍は輪の穴をいっとき閉じるが、最初の1回はすべてまた開いた。輪の寿命が縮むとは言えない", x=.06, y=.97, ha="left", fontsize=19); f.text(.06, .895, "置いたもの：化学が形を押す力とその強さ、食べ物、体が壊れること。計算から出たもの：輪、拍、穴がふさがること、また開くこと。破れたあとは触っていない。\n青（押す力をならす）は、拍の押す働きだけを消した比べる相手で、自然の法則ではない。", color=G)
f.savefig(H / "analysis" / "before.png", dpi=125)
