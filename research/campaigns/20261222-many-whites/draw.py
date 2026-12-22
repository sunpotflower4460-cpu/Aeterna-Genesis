"""draw.py DIR -> analysis/soap_torus.png : the soap pieces with exactly one hole, by casting rays into the computed field (nothing added).
The box has no edges, so the box is repeated 3x3x3 and one whole copy of the piece is cut out. Other stuff in the box is not drawn."""
import sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.ndimage import binary_dilation, label, map_coordinates
import tori
shape = tori.shape; D = sys.argv[1]; n = 48; ld = lambda w: np.fromfile(f"{D}/{w}.core", "u1").reshape(-1, n, n, n)
bg = np.array([15, 28, 43]) / 255


def whole(f):
    for r in shape.report(f > 100, 20):
        if r["handles"] == 1 and r["cavities"] == 0 and not tori.wraps(r["mask"]):
            lab, k = label(np.tile(r["mask"], (3, 3, 3)))
            ids, c = np.unique(lab[lab > 0], return_counts=True); full = ids[c == c.max()]; m = lab == full[len(full) // 2]; p = np.argwhere(m); lo, hi = np.maximum(p.min(0) - 3, 0), p.max(0) + 4; s = tuple(slice(a, b) for a, b in zip(lo, hi))
            return np.where(binary_dilation(m[s], iterations=2), np.tile(f, (3, 3, 3))[s], 0), m[s], r["cells"]


def cast(f, ax, half, px=420):
    ax = ax / np.linalg.norm(ax); u = np.cross(ax, [0, 0, 1.] if abs(ax[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(ax, u); c = (np.array(f.shape) - 1) / 2; F = np.pad(f, 1)
    g = np.linspace(-half, half, px); X, Y = np.meshgrid(g, g); at = lambda p: map_coordinates(F, [q + 1 for q in p], order=1, mode="constant"); R = np.linalg.norm(f.shape) / 2; depth = np.full(X.shape, np.inf)
    for d in np.arange(-R, R, .5)[::-1]: depth[at([c[i] + X * u[i] + Y * v[i] - ax[i] * d for i in range(3)]) > 100] = d
    ok = np.isfinite(depth); dd = np.where(ok, depth, 0); p = [c[i] + X * u[i] + Y * v[i] - ax[i] * dd for i in range(3)]
    G = np.stack([at([p[j] + (i == j) for j in range(3)]) - at([p[j] - (i == j) for j in range(3)]) for i in range(3)]); G /= np.linalg.norm(G, axis=0) + 1e-9; L = ax - .5 * v + .4 * u; L /= np.linalg.norm(L)
    return ok, .3 + .7 * np.clip(-(G * L[:, None, None]).sum(0), 0, 1)


def near(f, ax, half, px=420):
    """how near the first thing a ray meets is (inf = nothing)"""
    ax = ax / np.linalg.norm(ax); u = np.cross(ax, [0, 0, 1.] if abs(ax[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(ax, u); c = (np.array(f.shape) - 1) / 2; F = np.pad(f, 1); g = np.linspace(-half, half, px); X, Y = np.meshgrid(g, g); R = np.linalg.norm(f.shape) / 2; depth = np.full(X.shape, np.inf)
    for d in np.arange(-R, R, .5)[::-1]: depth[map_coordinates(F, [c[i] + X * u[i] + Y * v[i] - ax[i] * d + 1 for i in range(3)], order=1, mode="constant") > 100] = d
    return depth


if __name__ == "__main__":
    a2, a3, l2 = ld("a2"), ld("a3"), ld("long2"); show = [(a3, 3, "run B  t = 30"), (a3, 10, "run B  t = 100"), (a3, 30, "run B  t = 300"), (a2, 11, "run A  t = 110"), (a2, 30, "run A  t = 300"), (l2, 60, "run A  t = 1500")]
    fig, axs = plt.subplots(2, 3, figsize=(12, 8.5), facecolor=bg)
    for a, (F, k, name) in zip(axs.flat, show):
        f, m, c = whole(F[k].astype(float)); e = np.linalg.eigh(np.cov(np.argwhere(m).T))[1]; w = e[:, 0] + .3 * e[:, 1]; im = np.tile(bg, (420, 420, 1)); half = 42 if k * (F is not l2) and c < 5000 else 60
        ok, s = cast(f, w, half); im[ok] = np.clip(np.array([1, .68, .34]) * s[ok, None] * 1.05, 0, 1); a.imshow(im); a.set_axis_off(); a.set_title(f"{name}  ({c} cells)", color="#f3ead9", fontsize=14); print(name, c, m.shape)
    fig.subplots_adjust(.01, .01, .99, .95, .02, .08); out = Path(__file__).parent / "analysis"; out.mkdir(exist_ok=True); fig.savefig(out / "soap_torus.png", dpi=110, facecolor=bg)
