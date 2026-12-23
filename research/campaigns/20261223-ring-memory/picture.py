"""picture.py DIR : (1) counts every twist a second way: mean phase in 24 slices round the ring, turns added up; compared with the reader. (2) draws one donut as computed, in two of its rhythms, at t=1000. Colour = phase. -> second_count.json, analysis/twist.png"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import run, ring
D = Path(sys.argv[1]); H = Path(__file__).resolve().parent; w = lambda x: (x + np.pi) % (2 * np.pi) - np.pi
def middle(m):
    v = np.argwhere(m); n = m.shape[0]; c = np.angle(np.exp(2j * np.pi * v / n).mean(0)) * n / 2 / np.pi; x = (v - c + n / 2) % n - n / 2; c = c + x.mean(0); x = x - x.mean(0); return v, x, c, np.linalg.svd(x, full_matrices=False)[2]
same = tot = 0; bad = []; pick = None
for q in sorted(D.glob("box-*.last.npy")):
    P = np.load(q); k = q.name[:10]; f = np.fromfile(D / f"{k}.core", "u1").reshape(-1, 48, 48, 48)[-1]
    for r in ring.tori.shape.report(f > 100, 20):
        if r["handles"] != 1 or ring.tori.wraps(r["mask"]) or ring.donut.ends(r["mask"]) != 1: continue
        v, x, c, ax = middle(r["mask"]); s = ((np.arctan2(x @ ax[1], x @ ax[0]) + np.pi) / 2 / np.pi * 24).astype(int) % 24; t = []
        for i, p in enumerate(P):
            z = np.array([p[tuple(v[s == j].T)].sum() for j in range(24)]); a = abs(round(float(w(np.diff(np.angle(np.r_[z, z[0]]))).sum() / 2 / np.pi))); b = ring.twist(r["mask"], p)[0]; tot += 1; same += a == abs(b); t.append(abs(b))
            if a != abs(b): bad.append((k, i, a, b))
        flat = np.linalg.svd(x, compute_uv=False)
        if 0 in t[:3] and 1 in t[:3] and (pick is None or flat[1] / flat[0] > pick[0]): pick = (flat[1] / flat[0], k, f, P, r["mask"], c, ax, t.index(0), t[:3].index(1))
res = dict(counted=tot, both_ways_agree=same, differ=[[str(y) for y in b] for b in bad]); print(res); json.dump(res, open(H / "second_count.json", "w"))
_, k, f, P, M, c, ax, i0, i1 = pick; print("drawn", k, i0, i1); from scipy.ndimage import binary_dilation
f = np.where(binary_dilation(M, iterations=2), f, 0).astype(float); n = 48; th = np.radians(48); e = ax[0]; up = np.cos(th) * ax[2] + np.sin(th) * ax[1]; to = np.cross(e, up); N = 420; g = np.linspace(-10, 10, N); X, Y = np.meshgrid(g, -g); hit = np.full((N, N), np.nan);
for d in np.arange(12, -12, -.1):
    pts = c[:, None] + e[:, None] * X.ravel() + up[:, None] * Y.ravel() + to[:, None] * d; h = (map_coordinates(f, pts, order=1, mode="grid-wrap") > 100).reshape(N, N) & np.isnan(hit); hit[h] = d
ok = ~np.isnan(hit); at = c[:, None] + e[:, None] * X[ok] + up[:, None] * Y[ok] + to[:, None] * (hit[ok] - .5); G = np.array([map_coordinates(a_, at, order=1, mode="grid-wrap") for a_ in np.gradient(f)]); G = -G / (np.linalg.norm(G, axis=0) + 1e-9); L = to * .75 + up * .6 - e * .3; L /= np.linalg.norm(L); sh = .45 + .55 * np.clip(L @ G, 0, 1)
fig, A = plt.subplots(1, 2, figsize=(10, 5.4), facecolor="#0f1b2a")
for a_, i, t in zip(A, (i0, i1), ("twist 0", "twist 1")):
    p = P[i]; z = map_coordinates(p.real, at, order=1, mode="grid-wrap") + 1j * map_coordinates(p.imag, at, order=1, mode="grid-wrap"); im = np.tile(np.array([.06, .105, .165]), (N, N, 1)); im[ok] = np.clip(plt.cm.hsv((np.angle(z) / 2 / np.pi) % 1)[:, :3] * sh[:, None], 0, 1); a_.imshow(im); a_.set_axis_off(); a_.set_title(t, color="#f3ead9", fontsize=17)
fig.subplots_adjust(.01, .01, .99, .9, .02); fig.savefig(H / "analysis/twist.png", dpi=140, facecolor="#0f1b2a")
