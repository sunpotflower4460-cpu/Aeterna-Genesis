"""picture.py : reruns one registered box (checks it is identical) and draws -> analysis/breathing-rings.png"""
import json
from pathlib import Path
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from explore import rows  # before pilotr: another campaign on its path has a readout.py too
import rhythm, pilotr
H = Path(__file__).resolve().parent; plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "axes.unicode_minus": False, "font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "text.color": "#0b0b0b", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"}); BL, OR, GR = "#2a78d6", "#eb6834", "#8a8880"
Q, N = rows("main", 1), rows("nopush", 1); by = {}
for x in Q: by.setdefault(x["run"], []).append(x)
gap = {k: max(x["swing"] for x in v if not x["turns"]) - min(x["swing"] for x in v if x["turns"]) for k, v in by.items() if any(x["turns"] for x in v) and any(not x["turns"] for x in v)}
key = sorted(gap, key=gap.get)[len(gap) // 2]; print("box with the middle gap", key, gap[key], "of", len(gap))
r = json.loads((H / "evidence" / f"{key}.json").read_text()); O = rhythm.grow(r["params"], r["params"]["seed"], 400, n=48); T = [x for x in pilotr.follow(O, r["params"], 4) if x["life"] >= 60 or (x["kind"] == 1 and x["t0"] <= 100)]
assert [x["y"] for x in T] == [x["y"] for x in r["tracks"]]; print("rerun identical to the evidence")
P = [(x, pilotr.beat(O, x, 4)) for x in T if x["kind"] == 1 and x["plain"] > .5 * len(x["y"]) and x["t0"] <= 100 and x["t0"] + x["life"] >= 400]; A = max([p for p in P if not p[1]["turns"]], key=lambda p: p[1]["swing"]); B = min([p for p in P if p[1]["turns"]], key=lambda p: p[1]["swing"]); print(A[1], B[1])
f = plt.figure(figsize=(12, 8.6), facecolor="#fcfcfb"); gs = f.add_gridspec(2, 3, width_ratios=[1, 1, 1.05], hspace=.42, wspace=.32, left=.07, right=.93, top=.83, bottom=.09)
for j, ((x, b), col, name) in enumerate(((A, BL, "回転がそろった輪"), (B, OR, "回転がひねれた輪"))):
    i1 = (x["t0"] + x["life"]) // 4; Z = np.array([o[1] for o in O[i1 - len(x["y"]) // 2:i1 + 1]], float); t = np.arange(len(Z)); Z -= Z.mean(0); e = np.exp(-2j * np.pi * t * 4 / b["period"]) * np.hanning(len(t)); c = np.tensordot(e, Z, 1); m = x["mask"]; v = np.argwhere(m).astype(float)
    for d in range(3): a0 = np.angle(np.exp(2j * np.pi * v[:, d] / 48).mean()) * 48 / 2 / np.pi; v[:, d] = (v[:, d] - a0 + 24) % 48 - 24
    s = np.linalg.svd(v - v.mean(0), full_matrices=False)[2]; q = (v - v.mean(0)) @ s.T; dev = abs(np.angle(c[m] * np.conj(c[m].sum()), deg=True)); o = np.argsort(q[:, 2]); ax = f.add_subplot(gs[0, j]); im = ax.scatter(q[o, 0], q[o, 1], c=dev[o], s=26, vmin=0, vmax=180, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#d6e6fa", "#5598e7", "#0d366b"]), lw=0); ax.set_aspect("equal"); ax.set_xlim(-14, 14); ax.set_ylim(-14, 14); ax.axis("off"); ax.set_title(f"{name}\nそろい方 {b['C']:.2f}、呼吸 {100 * b['swing']:.1f}%", fontsize=12)
    ax = f.add_subplot(gs[1, j]); y = np.array(x["y"]); y = y[-len(y) // 2 - 1:]; tt = x["t0"] + 4 * np.arange(len(x["y"]))[-len(y):]; ax.plot(tt, 100 * (y / y.mean() - 1), color=col, lw=2); ax.set_ylim(-9, 9); ax.axhline(0, color="#d8d6cf", lw=1, zorder=0); ax.set_xlabel("時間"); ax.set_title("せっけんの量の増減（%）", fontsize=11, loc="left")
ca = f.add_axes([.24, .475, .2, .014]); cb = f.colorbar(im, cax=ca, orientation="horizontal", ticks=[0, 90, 180]); cb.outline.set_visible(False); ca.set_title("輪全体の拍からのずれ（度）", fontsize=9, color="#52514e", pad=4)
ax = f.add_subplot(gs[:, 2])
for S, col, lab in (([x for x in Q if not x["turns"]], BL, "ひねりなし"), ([x for x in Q if x["turns"]], OR, "ひねりあり"), (N, GR, "押し合う力なし")): ax.scatter([x["C"] for x in S], [100 * x["swing"] for x in S], s=48, color=col, edgecolor="#fcfcfb", lw=1, label=f"{lab}（{len(S)}個）")
ax.set_yscale("log"); ax.set_yticks([.01, .1, 1, 5]); ax.set_yticklabels(["0.01", "0.1", "1", "5"]); ax.minorticks_off(); ax.set_xlim(0, 1); ax.set_xlabel("回転のそろい方（1＝全部いっしょ）"); ax.set_title("呼吸の大きさ（%、目もりは10倍ずつ）", fontsize=11, loc="left"); ax.grid(axis="y", color="#e8e6df", lw=.8); ax.set_axisbelow(True); ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(.29, .49), fontsize=10)
f.suptitle("回転がそろった輪ほど、大きく呼吸していた", x=.07, y=.965, ha="left", fontsize=17); f.text(.07, .915, "各場所の拍は最初に入れたもの。輪と、回転がそろうかどうかは計算から出たもの。輪どうしの比較は登録外の探索。", fontsize=10.5, color="#52514e"); f.savefig(H / "analysis" / "breathing-rings.png", dpi=150)
