"""picture.py DIR seed twisted_hseed plain_hseed x y z : the same ring of the same box, with and without a twist, as computed. Colour = phase of the rhythm. Repeats both runs and checks them against the stored ones."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates, binary_dilation
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import push
D = Path(sys.argv[1]); seed, a, b = map(int, sys.argv[2:5]); at = np.array(list(map(float, sys.argv[5:8]))); T = (140, 200, 300, 600); S = push.ring.tori.shape; BG = np.array([.06, .105, .165])
def go(q): return push.grow(f"{D}/pic-{seed}-{q}", -.92, .85, seed, 600, hseed=q)
def draw(f, p, m, c, ax):
    f = np.where(binary_dilation(m, iterations=2), f, 0).astype(float); th = np.radians(52); e = ax[0]; up = np.cos(th) * ax[2] + np.sin(th) * ax[1]; to = np.cross(e, up); N = 300; g = np.linspace(-11, 11, N); X, Y = np.meshgrid(g, -g); hit = np.full((N, N), np.nan); s = lambda q, pt: map_coordinates(q, pt, order=1, mode="grid-wrap")
    for d in np.arange(13, -13, -.1): h = (s(f, c[:, None] + e[:, None] * X.ravel() + up[:, None] * Y.ravel() + to[:, None] * d) > 100).reshape(N, N) & np.isnan(hit); hit[h] = d
    ok = ~np.isnan(hit); q = c[:, None] + e[:, None] * X[ok] + up[:, None] * Y[ok] + to[:, None] * (hit[ok] - .5); G = -np.array([s(x, q) for x in np.gradient(f)]); G /= np.linalg.norm(G, axis=0) + 1e-9; L = to * .75 + up * .6 - e * .3; L /= np.linalg.norm(L); z = s(p.real, q) + 1j * s(p.imag, q); im = np.tile(BG, (N, N, 1)); im[ok] = plt.cm.hsv((np.angle(z) / 2 / np.pi) % 1)[:, :3] * (.45 + .55 * np.clip(L @ G, 0, 1))[:, None]; return im
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(go, (a, b)))
    for q, (F, P) in zip((a, b), R): print("repeat equals the stored run:", bool(np.array_equal(F, np.fromfile(D / f"push-{seed}-{q}.core", "u1").reshape(F.shape))))
    fig, A = plt.subplots(2, 4, figsize=(13, 7), facecolor=BG); view = None
    for row, (F, P), name in zip(A, R, ("with a twist", "without")):
        m = None
        for x, t in zip(row, T):
            i = t // 20
            if m is None:
                r = min(S.report(F[i] > 100, 20), key=lambda r: np.linalg.norm((np.array(__import__("fate").middle(r["mask"])) - at + 24) % 48 - 24)); m = r["mask"]
            else:
                for j in range(prev + 1, i + 1): lab = S.pieces(F[j] > 100); c = np.bincount(lab[m]); c[0] = 0; m = lab == c.argmax()
            prev = i; v = np.argwhere(m); c = np.array(__import__("fate").middle(m)); y = (v - c + 24) % 48 - 24; c = c + y.mean(0); y = y - y.mean(0)
            if view is None: view = np.linalg.svd(y, full_matrices=False)[2]
            h = [r["handles"] for r in S.report(m, 20)]; print(name, t, "holes", h, "cells", int(m.sum())); x.imshow(draw(F[i], P[i], m, c, view)); x.set_axis_off(); x.set_title(f"{name}   t = {t}", color="#f3ead9", fontsize=14)
    fig.subplots_adjust(.01, .01, .99, .94, .02, .08); fig.savefig(Path(__file__).resolve().parent / "analysis/same_ring.png", dpi=110, facecolor=BG)
