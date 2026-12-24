"""picture.py -> analysis/flowing-white.png (evidence/, evidence_long/, analysis/ring.npz = one kept ring, frames t = 124, 140, 164, 244)"""
import json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np
from scipy import ndimage
from read import D, H
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 11, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
Z = np.load(H / "analysis" / "ring.npz"); W = [124, 140, 164, 244]
U, V = (Z["u"], Z["v"]) if len(Z["u"]) == 4 else (Z["u"][[(t - 100) // 4 for t in W]], Z["v"][[(t - 100) // 4 for t in W]])
if len(Z["u"]) != 4: np.savez_compressed(H / "analysis" / "ring.npz", u=U, v=V)
f = plt.figure(figsize=(14, 9.6), facecolor="#fcfcfb"); lab, _ = ndimage.label(U[0] > 100); m = lab == np.bincount(lab[lab > 0]).argmax(); P = np.argwhere(m); c = P.mean(0); A = np.linalg.svd(P - c, full_matrices=False)[2]; ex, ey, ax = A; n = 90; s = np.linspace(-14, 14, n); fw = matplotlib.colors.LinearSegmentedColormap.from_list("w", ["#fcfcfb", "#f3b08e", "#eb6834", "#8f3412"])
def at(F, x, y, z): q = c[:, None] + np.outer(ex, x.ravel()) + np.outer(ey, y.ravel()) + np.outer(ax, z.ravel()); return ndimage.map_coordinates(F.astype(float), q, order=1, mode="nearest").reshape(x.shape)
X, Y, S = np.meshgrid(s, s, np.linspace(-9, 9, 40), indexing="ij"); g1, g2 = np.meshgrid(s, np.linspace(-10, 10, 64), indexing="ij"); a1, a2 = np.meshgrid(np.linspace(-13, 13, 14), np.linspace(-9, 9, 10), indexing="ij")
for i, (u, v, name) in enumerate(zip(U, V, ("拍の前", "拍で縮む", "戻りはじめ", "次の拍の前"))):
    lb, k = ndimage.label(u > 0); keep = np.bincount(lb[m & (lb > 0)], minlength=k + 1).argmax(); w = np.where(lb == keep, u, -100)
    p = f.add_axes([.04 + .235 * i, .62, .215, .235]); p.imshow(np.maximum(at(w, X, Y, S) / 100., 0).sum(2).T, origin="lower", extent=[-14, 14] * 2, cmap=fw, vmin=0, vmax=20); p.set_axis_off(); p.set_title(f"{name}（t={W[i]}）", fontsize=12, loc="left")
    p = f.add_axes([.04 + .235 * i, .43, .215, .17]); p.contourf(g1, g2, at(w, g1, 0 * g1, g2), levels=[0, 1e9], colors=["#f3b08e"]); vm = np.array([q[m].mean() for q in v]); h = [at(v[j] - vm[j], a1, 0 * a1, a2) for j in range(3)]; p.quiver(a1, a2, sum(e * q for e, q in zip(ex, h)), sum(e * q for e, q in zip(ax, h)), color="#2a78d6", scale=.6, width=.005); p.set_xlim(-14, 14); p.set_ylim(-10, 10); p.set_aspect("equal"); p.set_axis_off()
f.text(.04, .895, "上：穴の側から見た輪　下：輪を縦に切った断面（オレンジ＝せっけん、青い矢印＝液の流れ、輪と一緒に動いて見たもの、矢印の縮尺は共通。見る向きは最初の輪に合わせて固定）", color="#52514e")
b = f.add_axes([.055, .075, .4, .27]); t = np.arange(100, 801, 4); L = {s_: json.loads((H / "evidence_long" / f"long-{s_}.json").read_text())["rings"] for s_ in range(225701, 225711)}
for a, col, nm, ty in (("none", "#52514e", "流れない", 5), ("mid", "#1baf7a", "中くらい", 30), ("thin", "#2a78d6", "さらさら", 0)):
    R = [x for r in (L if a == "thin" else D[a]).values() for x in r]; e = 800 if a == "thin" else 400; q = t[t <= e]; y = [100 * np.mean([x["fate"] == "kept" or x["t"] > z for x in R]) for z in q]; b.step(q, y, where="post", color=col, lw=2); xl = {"none": (285, 5), "mid": (290, 47), "thin": (520, 31)}[a]; b.text(*xl, f"{nm}（{len(R)}個）", color="#0b0b0b"); b.plot([xl[0] - 6], [xl[1] + 2.5], "s", color=col, ms=6)
b.set_ylim(0, 105); b.set_xlim(95, 805); b.set_xlabel("時間"); b.set_title("残っている輪（%）：拍が来るたびに減る", loc="left", fontsize=12)
x = [x for x in L[225707] if x["fate"] == "kept"][0]; l = np.array(x["log"]); tt = 100 + 4 * np.arange(len(l))
b = f.add_axes([.52, .235, .46, .11]); b.plot(tt, l[:, 0], color="#eb6834", lw=2); b.set_ylim(0); b.set_xticklabels([]); b.set_title("上の輪のせっけんの量（800まで残った）", loc="left", fontsize=12); b.set_xlim(95, 805)
b = f.add_axes([.52, .075, .46, .11]); b.axhline(0, color="#b5b3ab", lw=1); b.plot(tt, l[:, 11], color="#2a78d6", lw=2); b.set_xlabel("時間"); b.set_title("穴を通る流れ（プラスとマイナスは向き）", loc="left", fontsize=12); b.set_xlim(95, 805)
f.suptitle("液が流れる白では、輪が拍を乗り切りやすくなった。ただし、だんだん減った", x=.04, y=.965, ha="left", fontsize=17); f.savefig(H / "analysis" / "flowing-white.png", dpi=130)
