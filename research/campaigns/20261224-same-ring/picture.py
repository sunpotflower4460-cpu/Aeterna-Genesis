"""picture.py : from evidence/ only -> analysis/same-ring.png"""
import json, sys
from pathlib import Path
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "20261223-breath"))
from readout import groups
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "axes.unicode_minus": False, "font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "text.color": "#0b0b0b", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"}); BL, OR = "#2a78d6", "#eb6834"
D = []
for k, c in json.loads((H / "PLAN.json").read_text())["cases"].items():
    if k.startswith("main"): D += [dict(x["turning"], seed=c["seed"], at=x["at"], y=x["y"], t0=x["t0"]) for x in json.loads((H / "evidence" / f"{k}.json").read_text())["tracks"] if x["kind"] == 1 and x["plain"] > .5 * len(x["y"]) and x["t0"] <= 100 and x["turning"] and x["t0"] + x["life"] >= 400]
G = [g for g in groups(D) if len(g) > 1]; both = [g for g in G if any(x["turns"] for x in g) and any(not x["turns"] for x in g)]
rat = lambda g: np.mean([np.log(x["swing"]) for x in g if x["turns"]]) - np.mean([np.log(x["swing"]) for x in g if not x["turns"]]); g = sorted(both, key=rat)[len(both) // 2]; A, B = max((x for x in g if not x["turns"]), key=lambda x: x["C"]), min((x for x in g if x["turns"]), key=lambda x: x["C"]); print(len(G), "rings; shown:", g[0]["seed"], g[0]["at"], A["C"], A["swing"], B["C"], B["swing"])
f, (a, b) = plt.subplots(1, 2, figsize=(12, 5.8), facecolor="#fcfcfb", gridspec_kw=dict(width_ratios=[1.1, 1], wspace=.22, left=.06, right=.97, top=.76, bottom=.12))
for q in G: q = sorted(q, key=lambda x: x["C"]); a.plot([x["C"] for x in q], [100 * x["swing"] for x in q], color="#c9c7bf", lw=1.2, zorder=1)
for t, col, lab in ((0, BL, "ひねりなし"), (1, OR, "ひねりあり")): S = [x for q in G for x in q if bool(x["turns"]) == bool(t)]; a.scatter([x["C"] for x in S], [100 * x["swing"] for x in S], s=52, color=col, edgecolor="#fcfcfb", lw=1, zorder=2, label=f"{lab}（{len(S)}）")
a.set_xlim(0, 1); a.set_ylim(0, 2.5); a.set_xlabel("回転のそろい方（1＝全部いっしょ）"); a.set_title(f"呼吸の大きさ（%）。線は同じ輪どうし（{len(G)}個の輪）", loc="left", fontsize=11); a.legend(frameon=False, loc="upper left"); a.grid(axis="y", color="#e8e6df", lw=.8); a.set_axisbelow(True)
for x, col, lab in ((A, BL, "そろった回"), (B, OR, "ひねれた回")): y = np.array(x["y"]); n = len(y) // 2; t = x["t0"] + 4 * np.arange(len(y))[-n:]; y = y[-n:]; b.plot(t, 100 * (y / np.polyval(np.polyfit(t, y, 1), t) - 1), color=col, lw=2, label=f"{lab}（そろい方 {x['C']:.2f}、呼吸 {100 * x['swing']:.1f}%）")
b.axhline(0, color="#d8d6cf", lw=1, zorder=0); b.set_ylim(-5, 5); b.set_xlabel("時間"); b.set_title("1つの輪の、せっけんの量の増減（%。ゆっくりした変化は除く）", loc="left", fontsize=11); b.legend(frameon=False, loc="upper left")
f.suptitle("同じ輪でも、回転がそろうほど大きく呼吸した", x=.06, y=.965, ha="left", fontsize=17); f.text(.06, .865, "違うのは、最初の白に入れた化学のゆらぎの乱数だけ。各場所の拍は最初に入れたもの。\n輪と、回転がそろうかどうかは計算から出たもの。", fontsize=10.5, color="#52514e", va="center"); f.savefig(H / "analysis" / "same-ring.png", dpi=150)
