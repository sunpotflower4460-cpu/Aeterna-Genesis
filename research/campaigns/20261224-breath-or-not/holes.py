"""holes.py : NOT REGISTERED. From loop.json (and periods in pilots/) -> holes.json, analysis/breath-or-not.png. swing in % of the mean (one beat, 2nd order trend off); lag = by how many degrees of the beat the hole is behind the amount (180 = the hole is smallest when there is most soap)"""
import json
from pathlib import Path
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent; L = json.loads((H / "loop.json").read_text()); out = {}; t = np.arange(51) * 4.; h = np.hanning(51)
def c(y, per): y = np.array(y, float); return 100 * (np.exp(-2j * np.pi * t / per) * h * 2 / h.sum()) @ (y - np.polyval(np.polyfit(t, y, 2), t)) / y.mean()
for k, v in L.items():
    E = json.loads((H / "pilots" / f"{k}.json").read_text())["rings"]
    for x, e in zip(v, E):
        if None in x["hole"] or None in x["outer"]: print("not measured", k); continue
        p = e["beat"]["period"] if k[0] == "b" else 43.3; a, i, o = (c(x[q], p) for q in ("amount", "hole", "outer")); tube = c(np.array(x["outer"]) - x["hole"], p); out.setdefault(k.rsplit("-", 1)[0], []).append(dict(seed=x["seed"], C=x["C"], turns=e["beat"]["turns"], amount=abs(a), hole=abs(i), outer=abs(o), tube=abs(tube), lag=float(np.angle(a / i, deg=True) % 360), radius=float(np.mean(x["hole"])), hole_cells=abs(i) * np.mean(x["hole"]) / 100, work=x["work"]))
for k, v in out.items(): print(k, len(v), {q: round(float(np.median([x[q] for x in v])), 3) for q in ("amount", "hole", "outer", "tube", "radius", "work")}, "hole range", np.round([min(x["hole"] for x in v), max(x["hole"] for x in v)], 2), "lags", [round(x["lag"]) for x in v], "turns", [x["turns"] for x in v])
(H / "holes.json").write_text(json.dumps(out, indent=1))
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "axes.unicode_minus": False, "font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "text.color": "#0b0b0b", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"}); BL, OR = "#2a78d6", "#eb6834"
S = [x for k in L if k.startswith("b0.2-") for x in L[k]]; q = [x["hole"] for x in out["b0.2"]]; B = S[int(np.argsort(q)[len(q) // 2])]; N = L["still-225101"][0]; print("shown: the ring with the middle hole swing", sorted(q)[len(q) // 2])
f, ax = plt.subplots(1, 3, figsize=(13, 5), facecolor="#fcfcfb", gridspec_kw=dict(wspace=.28, left=.05, right=.98, top=.74, bottom=.13))
for a, x, name in ((ax[0], B, "呼吸する輪"), (ax[1], N, "呼吸しない輪（化学が拍を打たない白）")):
    for k, col, lab in (("amount", BL, "せっけんの量"), ("hole", OR, "穴の半径")): y = np.array(x[k]); a.plot(200 + t, 100 * (y - np.polyval(np.polyfit(t, y, 2), t)) / y.mean(), color=col, lw=2, label=lab)
    a.set_ylim(-7, 7); a.axhline(0, color="#d8d6cf", lw=1, zorder=0); a.set_xlabel("時間"); a.set_title(f"{name}\n平均からの増減（%。ゆっくりした変化は除く）", loc="left", fontsize=11); a.legend(frameon=False, loc="upper left", ncol=2)
for i, k in enumerate(("still", "b0.025", "b0.1", "b0.2")): v = [x["work"] for x in out[k]]; ax[2].scatter(i + np.linspace(-.15, .15, len(v)), v, s=46, color="#8a8880" if k == "still" else BL, edgecolor="#fcfcfb", lw=1)
ax[2].set_xticks(range(4)); ax[2].set_xticklabels(["拍なし", "押す力\n0.025", "押す力\n0.1", "押す力\n0.2"]); ax[2].set_title("化学が輪にする仕事（1拍あたり）\n点は輪1個", loc="left", fontsize=11); ax[2].grid(axis="y", color="#e8e6df", lw=.8); ax[2].set_axisbelow(True)
f.suptitle("呼吸する輪は、穴も広がったり縮んだりし、毎拍エネルギーを受け取っていた", x=.05, y=.965, ha="left", fontsize=16); f.text(.05, .875, "登録外の探索。拍を打つ化学は最初の白に入れたもの。輪は計算から出たもの。", fontsize=10.5, color="#52514e"); f.savefig(H / "analysis" / "breath-or-not.png", dpi=150)
