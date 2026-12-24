"""picture_push.py -> analysis/push.png (pilots/)"""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from read_push import o, H, J, np
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 11, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
f, (a, b) = plt.subplots(1, 2, figsize=(13, 5.8), facecolor="#fcfcfb"); f.subplots_adjust(left=.05, right=.98, top=.72, bottom=.15, wspace=.18); G = "#52514e"; C = {"near": "#2a78d6", "nearp15": "#eb6834", "nearp20": "#8f3412"}
W = [("near", 0, "1倍\n（前回）"), ("nearp15", 1, "1.5倍"), ("nearp20", 2, "2倍"), ("midp15", 3.6, "1.5倍"), ("midp20", 4.6, "2倍")]
for k, x, _ in W: v = 100 * o[k]["rings_flow_A"]; a.bar(x, v, .62, color="#2a78d6"); a.text(x, v + .12, f"{v:.1f}", ha="center")
a.axhline(5, color=G, lw=1.2, ls=(0, (4, 3))); a.text(5.0, 5.12, "先に決めた線 5%", ha="right", color=G, fontsize=10); a.set_ylim(0, 6); a.set_xticks([w[1] for w in W], [w[2] for w in W]); a.text(1, -1.12, "戻る速さ 1", ha="center", color=G); a.text(4.1, -1.12, "戻る速さ 0.3", ha="center", color=G); a.set_title("輪が使った食べ物Aのうち、流れが運んだ割合（%）\n横は、拍がせっけんを押す力", loc="left", fontsize=12)
t = np.arange(100, 401, 4); Y = {"near": "1倍（前回）", "nearp15": "1.5倍", "nearp20": "2倍"}; xy = {"near": (300, 4.15), "nearp15": (274, 1.15), "nearp20": (150, .15)}
for k, nm in Y.items(): R = J(k + "-flow")["rings"]; y = [sum(x["fate"] == "kept" or x["t"] > z for x in R) for z in t]; d = {"near": .04, "nearp15": 0, "nearp20": -.04}[k]; b.step(t, np.array(y) + d, where="post", color=C[k], lw=2); b.plot(xy[k][0] - 5, xy[k][1] + .08, "s", color=C[k], ms=6); b.text(*xy[k], nm)
b.set_ylim(-.1, 5.5); b.set_xlabel("時間"); b.set_title("残っている輪の数（液が流れる白、戻る速さ1）\n強く押すほど、早くなくなった", loc="left", fontsize=12)
f.suptitle("押す力を強めても、流れが運ぶ食べ物は5%に届かず、輪は残らなかった", x=.05, y=.96, ha="left", fontsize=17); f.text(.05, .865, "試し計算。どの白も同じ乱れの1箱、輪は5個ずつ。破れたあとは触っていない。", color=G); f.savefig(H / "analysis" / "push.png", dpi=130)
