"""picture.py -> analysis/ring.png : one ring of a calm white (64^3) as it becomes round and shrinks, with six cuts across it; and the rings of a stormy white. calm = box calm-227308 of the main run made again; stormy = a small box (64^3) for the picture"""
import ctypes, subprocess, sys, tempfile
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import ring as g, common, lineage
from scipy.ndimage import map_coordinates
w = tempfile.mkdtemp(); subprocess.run(["gcc", "-O3", "-shared", "-fPIC", str(g.H / "tracer.c"), "-o", w + "/t.so", "-lm"], check=True); lib = ctypes.CDLL(w + "/t.so"); lib.trace.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_double]
def films(c, T):
    o = {}
    for t, A in g.grow(dict(c, T=max(T))):
        if round(t) in T: A = np.ascontiguousarray(A); lib.trace(A.ctypes.data, c["n"], (w + "/l").encode(), t); o[round(t)] = (A.real, [x for x in lineage.frame(common.read_lines(w + "/l")[0][2]) if x["L"] >= 18])
    return o
TT = (22, 40, 60, 90)
b = dict(n=64, h=.75, dt=.1, every=1., seed=1); A = films(dict(b, b=0., c=.8, n=96, seed=227308), TT); S = films(dict(b, b=.5, c=-1.2), (150, 200, 250, 300)); f = plt.figure(figsize=(13, 9.6))
def smooth(p): q = np.concatenate([p[-4:], p, p[:4]]); return np.stack([np.convolve(q[:, a], np.ones(9) / 9, "valid") for a in range(3)], 1)
def box(ax, t): ax.set_title(t, fontsize=11); ax.set_box_aspect((1, 1, 1)); ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([]); [a.pane.set_facecolor("#f4f3ef") for a in (ax.xaxis, ax.yaxis, ax.zaxis)]
AT = np.array([.4, 75.9, 7.7])   # where this ring is in the record
pick = lambda F: min((x for x in F if x["ring"]), key=lambda x: np.linalg.norm((x["p"].mean(0) - AT + 48) % 96 - 48))
for i, t in enumerate(A):
    ax = f.add_subplot(3, 4, i + 1, projection="3d"); x = pick(A[t][1]); p = smooth(x["p"]); p = np.vstack([p, p[:1]]); p = p - p.mean(0); ax.plot(*p.T, color="#2a78d6", lw=3.5); [q((-34, 34)) for q in (ax.set_xlim, ax.set_ylim, ax.set_zlim)]; nr = np.linalg.svd(p)[2][2]; ax.view_init(np.degrees(np.arcsin(abs(nr[2]))) * .8 + 8, np.degrees(np.arctan2(nr[1], nr[0]))); box(ax, f"calm white, time {t}: length {x['L']:.0f}")
    q = g.cuts(A[t][0], x["p"])[0]; print("calm", t, round(x["L"]), "taiji share", round(q.mean(), 2), "round", round(g.round_(x["p"]), 2))
F, x = A[60][0], pick(A[60][1]); p = smooth(x["p"]); m = len(p); d = np.roll(p, -3, 0) - np.roll(p, 3, 0); d /= np.linalg.norm(d, axis=1)[:, None]; a = np.linspace(-11, 11, 111); X, Y = np.meshgrid(a, a, indexing="ij")
for i in range(8):
    j = i * m // 8; u = p[j] - p.mean(0); u -= u @ d[j] * d[j]; u /= np.linalg.norm(u); v = np.cross(d[j], u); s = map_coordinates(F, np.moveaxis(p[j] + X[..., None] * u + Y[..., None] * v, -1, 0), order=1, mode="grid-wrap"); ax = f.add_subplot(3, 8, 9 + i); ax.imshow(np.where(s > 0, .97, .1).T, cmap="gray", vmin=0, vmax=1, origin="lower", extent=(-11, 11, -11, 11)); ax.add_patch(plt.Circle((0, 0), 8, fill=False, color="#eb6834", lw=2.2)); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(f"cut {i + 1}", fontsize=10)
for i, t in enumerate(S):
    ax = f.add_subplot(3, 4, 9 + i, projection="3d"); k = 0
    for x in S[t][1]:
        p = smooth(x["p"]) if x["ring"] else x["p"]; o = np.floor(p.mean(0) / 64) * 64 if x["ring"] else 0; q = p - o
        if x["ring"]: ax.plot(*np.vstack([q, q[:1]]).T, lw=2.6, color=("#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#4a3aa7", "#e34948")[k % 8]); k += 1
        else:
            q = np.mod(q, 64); q[np.r_[False, np.abs(np.diff(q, axis=0)).max(1) > 32]] = np.nan; ax.plot(*q.T, lw=.8, color="#9a9890")
    box(ax, f"stormy white, time {t}: {k} rings")
f.text(.02, .625, "The ring at time 60, cut at eight places round it (black, white = two halves of the beat; the taiji ruler looks inside the orange circle):", fontsize=12)
f.subplots_adjust(left=.02, right=.98, top=.96, bottom=.02, hspace=.22, wspace=.08); f.savefig(g.H / "analysis" / "ring.png", dpi=110)
