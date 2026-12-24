"""flowpic.py : flow.json + budget.py's fields (FULL_DIR) -> analysis/energy-flow.png"""
import json
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from budget import *
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "axes.unicode_minus": False, "font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "text.color": "#0b0b0b", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"}); BL, OR, GR = "#2a78d6", "#eb6834", "#8a8880"
F = json.loads((H / "flow.json").read_text()); R = F["b0.2"]["rings"]; R = sorted(R, key=lambda x: x["heat_per_beat"]); r = R[1]; s = F["still"]["rings"][1]; print("shown", r["at"], r["heat_per_beat"]); t = np.arange(89)
pc = lambda M: 100 * (np.array(M) - np.polyval(np.polyfit(t, M, 1), t)) / np.mean(M)
f = plt.figure(figsize=(13, 5.8), facecolor="#fcfcfb"); g = f.add_gridspec(2, 3, left=.055, right=.97, top=.75, bottom=.11, wspace=.28, hspace=.5)
a = f.add_subplot(g[:, 0]); a.plot(r["Xin"], pc(r["M"]), color=BL, lw=2, label="呼吸する輪"); j = 12
for j in (8, 30, 52, 74): a.annotate("", (r["Xin"][j + 1], pc(r["M"])[j + 1]), (r["Xin"][j], pc(r["M"])[j]), arrowprops=dict(arrowstyle="-|>", color=BL, lw=1.5, mutation_scale=16))
a.scatter([np.mean(s["Xin"])], [0], s=70, color=GR, zorder=3, label="呼吸しない輪（1点から動かない）"); a.set_xlabel("輪の中の化学物質 X の濃さ"); a.set_title("行きと帰りで道が違う\nせっけんの量（平均からの%）", loc="left", fontsize=11); a.legend(frameon=False, loc="upper right", fontsize=10); a.set_ylim(-4.6, 6.2)
b = f.add_subplot(g[0, 1]); b.plot(300 + t, pc(r["M"]), color=BL, lw=2); b.axhline(0, color="#d8d6cf", lw=1, zorder=0); b.set_title("せっけんの量（平均からの%）", loc="left", fontsize=11)
c = f.add_subplot(g[1, 1], sharex=b); k = 1e3 / np.mean(r["M"]); c.plot(300 + t, k * np.array(r["heat"]), color=OR, lw=2, label="呼吸する輪"); c.plot(300 + t, 1e3 / np.mean(s["M"]) * np.array(s["heat"]), color=GR, lw=2, label="呼吸しない輪"); c.set_title("輪が出す熱（せっけんの量あたり）", loc="left", fontsize=11); c.set_xlabel("時間"); c.set_ylim(0, None); c.legend(frameon=False, fontsize=10, loc="upper right", ncol=2); c.set_ylim(0, c.get_ylim()[1] * 1.35)
z = np.load(f"{DIR}/full-b0.2.npz"); P = {**LAW, "b": -.2, "chi": -.3}; u = z["u"][:89].astype(float); hm = np.zeros((n,) * 3)
for i in range(0, 88, 2): _, _, _, _, _, _, mu = terms(u[i], z["X"][i].astype(float), z["Y"][i].astype(float), P); G = rfftn(mu + .2 * z["X"][i]) * (K2 < 9); hm += sum(bt(d * G) ** 2 for d in NY) / 44
from scipy.ndimage import map_coordinates
at = np.array(r["at"]); I = np.indices((n,) * 3).reshape(3, -1).T; v = (I - at + 24) % 48 - 24; near = np.linalg.norm(v, axis=1) < 13; w = np.maximum(u.mean(0).ravel()[near] + .5, 0); ax3 = np.linalg.svd(v[near] * np.sqrt(w)[:, None], full_matrices=False)[2]; rr, zz = np.linspace(0, 14, 71), np.linspace(-8, 8, 81); A = np.arange(48) * 2 * np.pi / 48; pts = at + rr[:, None, None, None] * (np.cos(A)[:, None] * ax3[0] + np.sin(A)[:, None] * ax3[1])[None, None] + zz[None, :, None, None] * ax3[2]
sm = lambda q: map_coordinates(np.pad(q, 2, mode="wrap"), (pts.reshape(-1, 3) % 48).T + 2, order=1).reshape(71, 81, 48).mean(2); q = sm(hm); M = pc(r["M"])
d = f.add_subplot(g[:, 2]); cm = matplotlib.colors.LinearSegmentedColormap.from_list("o", ["#fcfcfb", "#f6b48f", "#eb6834", "#7a2c0c"]); im = d.pcolormesh(rr, zz, q.T / q.max(), cmap=cm, shading="gouraud", vmin=0, vmax=1); d.contour(rr, zz, sm(u.mean(0)).T, [0], colors=[BL], linewidths=2); d.set_aspect("equal"); d.set_xlabel("穴のまんなかからの距離（マス）"); d.set_title("熱が出る場所（輪の片側の断面）\n青い線が輪のふち。濃いほど熱が多い", loc="left", fontsize=11); d.text(.4, -7.4, "← 穴", color="#52514e")
f.suptitle("呼吸する輪は、拍ごとに熱を出し続けていた", x=.055, y=.965, ha="left", fontsize=17); f.text(.055, .875, "登録外の探索（1つの箱）。熱は法則のエネルギーから計算した量で、温度ではない。拍を打つ化学は最初の白に入れたもの。", fontsize=10.5, color="#52514e"); f.savefig(H / "analysis" / "energy-flow.png", dpi=150)
