"""picture.py -> analysis/limited-fuel.png (all from evidence/, evidence2/)"""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from read2 import D, D2, swing, np, H
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 11, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
f, (a, b, c) = plt.subplots(1, 3, figsize=(14, 5.6), facecolor="#fcfcfb"); f.subplots_adjust(left=.05, right=.98, top=.72, bottom=.14, wspace=.28); O, B = "#eb6834", "#2a78d6"
cnt = lambda v: (sum(x["fate"] == "kept" for r in v.values() for x in r), sum(x["fate"] != "joined" for r in v.values() for x in r)); xs = [0, 1, 2, 3]; Y = [cnt(D[f"frag-{r}"]) for r in ("20.0", "0.1", "0.03", "0.01")]; Z = [cnt(D2["firm-20.0"]), cnt(D2["firm-0.1"])]
for X, V, col, name in ((np.array(xs) + .19, Y, O, "穴がふさがりやすい白"), (np.array([0, 1]) - .19, Z, B, "壊れにくい白")):
    a.bar(X, [100 * k / n for k, n in V], .36, color=col, label=name); [a.text(x, 100 * k / n + 2, f"{k}/{n}", ha="center", fontsize=10) for x, (k, n) in zip(X, V)]
a.set_xticks(xs, ["速い\n(20)", "遅い\n(0.1)", "もっと遅い\n(0.03)", "いちばん遅い\n(0.01) 呼吸は停止"], fontsize=9); a.set_ylim(0, 125); a.set_yticks([0, 50, 100]); a.legend(frameon=False, fontsize=10, loc="upper right"); a.set_xlabel("原料が戻る速さ"); a.set_title("最後まで残った輪（%）", loc="left", fontsize=12)
z = np.array([(swing(L[25:75, 0]) * 100, 100 * L[25:75, 3].sum() / L[25:75, 0].sum()) for r in D2["firm-0.1"].values() for x in r for L in [np.array(x["log"])] if len(L) >= 75]); b.scatter(z[:, 0], z[:, 1] / np.median(z[:, 1]) * 100, s=45, color=B, edgecolor="#fcfcfb"); b.set_ylim(0, 115); b.set_xlim(0); b.set_xlabel("呼吸の大きさ（%）"); b.set_title("せっけんの量あたりの原料の取り込み\n（まんなかの輪＝100）", loc="left", fontsize=12); b.text(.04, .1, "大きく呼吸しても、\n取り込みはほとんど同じ", transform=b.transAxes, color="#52514e")
g = np.random.default_rng(0)
for i, (q, nm) in enumerate((("firm-20.0", "速い"), ("firm-0.1", "遅い"))):
    for kept, mk in ((True, "o"), (False, "X")):
        y = np.array([100 * swing(np.array(x["log"])[:25, 0]) for r in D2[q].values() for x in r if len(x["log"]) >= 25 and (x["fate"] == "kept") == kept]); c.scatter(i + (0 if kept else .28) + g.uniform(-.09, .09, len(y)), y, s=40, marker=mk, color=B if kept else O, edgecolor="#fcfcfb", label=("残った輪" if kept else "失われた輪") if i else None)
c.set_xticks([.1, 1.14], ["原料が速く戻る", "原料が遅く戻る"]); c.set_ylim(0); c.set_xlim(-.4, 1.7); c.legend(frameon=False, loc="upper left", fontsize=10); c.set_title("呼吸の大きさ（%、t=100〜200）\n壊れにくい白、登録外", loc="left", fontsize=12)
f.suptitle("原料に限りがあると、呼吸する輪は残りにくくなった", x=.05, y=.96, ha="left", fontsize=17); f.text(.05, .865, "違うのは、最初の白に一様に入れた「原料が戻る速さ」だけ。隣とくっついた輪は除いた。", color="#52514e"); f.savefig(H / "analysis" / "limited-fuel.png", dpi=150)
