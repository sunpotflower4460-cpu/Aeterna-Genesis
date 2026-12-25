"""picture.py -> analysis/living.png"""
import json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np
from skimage.measure import marching_cubes
from read import H
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 12, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
O, B, G, V = "#eb6834", "#2a78d6", "#52514e", "#b5b3ab"; L = lambda k: json.loads((H / "evidence2" / f"{k}.json").read_text()); rings = lambda k: [x for x in L(k)["tracks"] if x["kind"] == "ring"]
f = plt.figure(figsize=(15, 11), facecolor="#fcfcfb"); Z = np.load(H / "analysis" / "snap.npz")
for i, (t, n) in enumerate(((0, "0：白"), (40, "40：破れたあと"), (200, "200"), (1600, "1600：最初の材料は1.5%以下"))):
    a = f.add_axes([.02 + .245 * i, .50, .235, .34], projection="3d"); u = Z[f"t{t}"].astype(float); a.set_facecolor("#fcfcfb")
    if t and u.max() > 100: v, q, _, _ = marching_cubes(u, 100); a.plot_trisurf(v[:, 0], v[:, 1], q, v[:, 2], color=O, lw=0, shade=True)
    a.set_xlim(0, 47); a.set_ylim(0, 47); a.set_zlim(0, 47); a.set_xticks([]); a.set_yticks([]); a.set_zticks([]); a.view_init(28, -50); a.set_title("時刻 " + n, fontsize=13, y=.97)
a = f.add_axes([.055, .08, .26, .30]); S = (225901, 225902, 225903)
for g, c in (("quiet", B), ("selfborn", O), ("nomakes", V), ("nofoods", G)):
    for s in S:
        for x in rings(f"{g}-{s}"): a.plot(200 + 4 * np.arange(len(x["soap"])), x["soap"], color=c, lw=1.5)
a.set_ylim(500, 1750); a.set_xlim(150, 1650); a.set_xlabel("時刻"); a.set_title("輪1つの大きさ（せっけんのます目）", loc="left", fontsize=13)
a.text(600, 1620, "オレンジ：拍のある輪　青：拍のない輪", fontsize=11); a.text(400, 640, "灰：食べ物なし・薄い灰：体を作れない\n→ すぐに穴がふさがる", fontsize=11)
b = f.add_axes([.385, .08, .26, .30]); x = rings("selfborn-225903")[0]["X"]; b.plot(200 + 4 * np.arange(len(x)), x, color=O, lw=2)
for x in rings("nofoods-225903"): b.plot(200 + 4 * np.arange(len(x["X"])), x["X"], color=G, lw=2)
b.set_xlim(150, 1650); b.set_ylim(0, None); b.set_xlabel("時刻"); b.set_title("輪の中の、化学の濃さ（1箱）", loc="left", fontsize=13); q = b.get_ylim()[1]; b.set_ylim(0, q * 1.2); b.text(200, q * 1.08, "オレンジ：食べ物が来続ける　灰：来ない", fontsize=11)
c = f.add_axes([.715, .08, .26, .30]); R = json.loads((H / "result2.json").read_text())["cases"]
for i, s in enumerate(range(225901, 225907)): p, w = R[f"edgebeat-{s}"]["lost_at"], R[f"edgequiet-{s}"]["lost_at"]; c.plot([p, w], [i, i], color=V, lw=2, zorder=1); c.plot(p, i, "o", color=O, ms=10); c.plot(w, i, "s", color=B, ms=9)
c.set_yticks(range(6), [f"箱{i + 1}" for i in range(6)]); c.set_ylim(-.6, 6.4); c.set_xlim(200, 1500); c.text(230, 5.75, "オレンジ丸：拍あり　青四角：拍なし", fontsize=11); c.set_xlabel("輪の穴がふさがった時刻（箱ごとの中央値、1400＝まだ残る）"); c.xaxis.label.set_size(10.5); c.set_title("飢えたとき、拍のある輪が先にふさがる", loc="left", fontsize=13)
f.suptitle("中身が替わり続けても、穴のある輪は残った", x=.055, y=.965, ha="left", fontsize=20); f.text(.055, .895, "置いたもの：法則、食べ物、体が少しずつ壊れること、最初の濃さと乱れ。計算から出たもの：輪、玉、拍、大きさが保たれること。破れたあとは触っていない。", color=G)
f.savefig(H / "analysis" / "living.png", dpi=125)
