"""Views of wind-s223303 (run.py keeps its density as wind-s223303.fill.npz).   python figure.py evidence/runs analysis/drop.png"""
import sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
r = np.load(sys.argv[1] + "/wind-s223303.fill.npz")["rho"].astype(float) / 200
T = [0, 120, 164, 200, 240, 300, 400]
f, ax = plt.subplots(2, len(T), figsize=(14, 4.4), facecolor="#0b0e14")
for i, t in enumerate(T):
    for j, a in enumerate((2, 0)):
        im = r[t // 4].sum(a)
        ax[j, i].imshow(np.roll(im, 0) if j else im.T, cmap="magma", vmin=0, vmax=14, origin="lower"); ax[j, i].set_xticks([]); ax[j, i].set_yticks([])
    ax[0, i].set_title(f"t = {t}", color="w")
ax[0, 0].set_ylabel("sum over axis 2", color="w"); ax[1, 0].set_ylabel("sum over axis 0", color="w")
f.tight_layout(); f.savefig(sys.argv[2], dpi=110, facecolor=f.get_facecolor())
