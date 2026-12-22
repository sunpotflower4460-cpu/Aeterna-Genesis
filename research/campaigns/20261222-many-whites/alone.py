"""alone.py IN.npy OUT.npy : keep only the donut (the piece with one hole), everything else becomes the empty background. THIS IS TOUCHING the box: a separate check, not a result from white."""
import sys
import numpy as np
from scipy.ndimage import distance_transform_edt
import tori
u = np.load(sys.argv[1]); P = tori.shape.report(u > 0, 20); T = [r["mask"] for r in P if r["handles"] == 1 and not tori.wraps(r["mask"])]; assert len(T) == 1
O = np.zeros(u.shape, bool)
for r in P:
    if r["mask"] is not T[0]: O |= r["mask"]
d = lambda m: distance_transform_edt(~np.tile(m, (3, 3, 3)))[tuple(slice(k, 2 * k) for k in u.shape)]
out = d(O) < d(T[0]); bg = np.median(u[u < 0]); v = np.where(out, bg, u); print("donut", T[0].sum(), "background", bg, "mean", v.mean()); np.save(sys.argv[2], v)
if len(sys.argv) > 3:                                                      # third argument: background level (the 'dry' runs used -1.16359, where the lone runs settled)
    m = v < -.95; v[m] += float(sys.argv[3]) - bg; np.save(sys.argv[2], v); print("dry mean", v.mean())
