"""picture.py -> analysis/light-white.png (evidence_phase_long/, evidence_phase/, analysis/line-ring.npz)"""
import json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from phase import *
plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 11, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
Z = np.load(H / "analysis" / "line-ring.npz"); W = list(Z["t"]); T_ = np.unpackbits(Z["line"])[:len(W) * 64 ** 3].reshape(len(W), 64, 64, 64).astype(bool); B = {s: json.loads((H / "evidence_phase_long" / f"long-{s}.json").read_text()) for s in range(226301, 226309)}
ring = [x for x in B[226306]["rings"] if x["t0"] == 72 and x["life"] == 452][0]; f = plt.figure(figsize=(14, 9.2), facecolor="#fcfcfb")
for i, t in enumerate(W[1:5]):
    M = near(T_[i + 1]); R = [q["mask"] for q in tori.shape.report(M, 12) if q["cells"] == ring["size"][(t - 72) // 4]]; assert len(R) == 1, (t, len(R)); from scipy import ndimage; lab, _ = ndimage.label(np.tile(R[0], (3, 3, 3)), np.ones((3, 3, 3))); n_ = np.bincount(lab.ravel()); n_[0] = 0; full = int(R[0].sum()); k_ = int(np.flatnonzero(n_ == n_.max())[0]); assert n_[k_] == full; P = np.argwhere((lab == k_) & np.tile(T_[i + 1], (3, 3, 3))).astype(float); m_ = (P.max(0) + P.min(0)) / 2; P -= m_; dep = P @ np.array([np.cos(np.radians(40)), np.sin(np.radians(40)), .45])
    p = f.add_axes([.01 + .245 * i, .47, .24, .37], projection="3d"); p.scatter(*P.T, s=26, c=dep, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("o", ["#f7cdb8", "#eb6834", "#8f3412"]), lw=0, alpha=1); [g((-32, 32)) for g in (p.set_xlim, p.set_ylim, p.set_zlim)]; p.set_xticks([]); p.set_yticks([]); p.set_zticks([]); p.set_box_aspect((1, 1, 1), zoom=1.35); p.set_axis_off(); p.view_init(24, 40); p.set_title(f"t={t}", fontsize=12)
b = f.add_axes([.06, .08, .4, .31]); C = {226303: ("#eb6834", "580"), 226306: ("#2a78d6", "452"), 226307: ("#1baf7a", "264")}
for s, (col, nm) in C.items():
    x = max((x for x in B[s]["rings"]), key=lambda x: x["life"]); t = x["t0"] + 4 * np.arange(len(x["size"])); b.plot(t, x["size"], color=col, lw=2); b.text(t[-1] + 8, x["size"][-1], f"続いた時間 {nm}", va="center", fontsize=10)
b.set_xlim(0, 800); b.set_ylim(0); b.set_xlabel("時間"); b.set_title("長く続いた輪の大きさ（線に沿ったマスの数）", loc="left", fontsize=12)
b = f.add_axes([.55, .08, .42, .31])
for s in B: r = np.array(B[s]["rec"]); b.plot(r[5:, 0], r[5:, 2], color=C.get(s, ("#b5b3ab",))[0], lw=2 if s in C else 1.2, zorder=3 if s in C else 1)
for s in C: x = max((x for x in B[s]["rings"]), key=lambda x: x["life"]); e = x["t0"] + x["life"]; b.plot(e, np.array(B[s]["rec"])[e // 4, 2], "o", color=C[s][0], ms=9, mec="#fcfcfb", mew=2, zorder=4)
b.set_xlabel("時間"); b.set_xlim(0, 1200); b.set_ylim(0, 1.05); b.set_title("箱全体のそろい具合（1＝全部同じタイミング）　丸＝左の輪がなくなった時", loc="left", fontsize=12)
f.text(.02, .89, "1つの箱の同じ輪を追ったもの（下の青い線の輪）。光が消える1本の閉じた線。濃いほど手前。ほかの線は描いていない", color="#52514e"); f.suptitle("光の白：光が消える線の輪がひとりでに生まれ、長く続いてから、なくなった", x=.02, y=.965, ha="left", fontsize=17); f.savefig(H / "analysis" / "light-white.png", dpi=130)
