"""show.py CORE n OUT.png t1 t2 ... [every=10] : the box as computed. Orange = plain donut, sand = other one-hole pieces, blue-grey = the rest."""
import importlib.util, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.ndimage import binary_dilation
import donut
_a = sys.argv; sys.argv = ["x", "/x"]; _s = importlib.util.spec_from_file_location("mw_draw", donut.Path(donut.tori.__file__).parent / "draw.py"); dr = importlib.util.module_from_spec(_s); _s.loader.exec_module(dr); sys.argv = _a
core, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; ts = [int(t) for t in sys.argv[4:]]; F = np.fromfile(core, "u1").reshape(-1, n, n, n)
fig, axs = plt.subplots(1, len(ts), figsize=(4.6 * len(ts), 5), facecolor=dr.bg, squeeze=False)
for a, t in zip(axs.flat, ts):
    f = F[t // 10].astype(float); layer = [np.zeros(f.shape, bool) for _ in range(3)]
    for r in donut.shape.report(f > 100, 20):
        one = r["handles"] == 1 and not donut.tori.wraps(r["mask"]); layer[0 if one and donut.ends(r["mask"]) == 1 else 1 if one else 2] |= r["mask"]
    owner = np.argmax([binary_dilation(m, iterations=2) for m in layer], 0); any_ = np.any([binary_dilation(m, iterations=2) for m in layer], 0); best = None; im = np.tile(dr.bg, (420, 420, 1)); ax = np.array([.35, .5, .79])
    ok, s = dr.cast(np.where(any_, f, 0), ax, 40)                          # one cast for the light, then colours by which piece the ray meets first
    cols = np.array([[1, .66, .3], [.86, .8, .62], [.36, .47, .58]]); k = np.full(ok.shape, 2); depth = []
    for i in range(3): depth.append(dr.near(np.where(layer[i] | (binary_dilation(layer[i], iterations=2) & (owner == i)), f, 0), ax, 40))
    k = np.argmin(depth, 0); im[ok] = np.clip(cols[k[ok]] * s[ok, None] * 1.05, 0, 1); a.imshow(im); a.set_axis_off(); a.set_title(f"t = {t}", color="#f3ead9", fontsize=15)
fig.subplots_adjust(.01, .01, .99, .92, .02, 0); fig.savefig(out, dpi=100, facecolor=dr.bg)
