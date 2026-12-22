"""3D runs, first seed (run.py keeps every 20 time units).   python figure.py DIR analysis/fed-drop.png"""
import sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
A = [("fed30-s224101", "fed (m2 = 1.3)"), ("stop-s224101", "food stopped at t = 200"), ("fed20-s224101", "less food (m2 = 1.2)"), ("none-s224101", "no food")]
T = [0, 120, 180, 220, 260, 320]
f, ax = plt.subplots(2 * len(A), len(T), figsize=(11, 15.4), facecolor="#0b0e14")
for k, (n, label) in enumerate(A):
    r = np.load(f"{sys.argv[1]}/{n}.npz")["rho"].astype(float) / 200
    for i, t in enumerate(T):
        for j, a in enumerate((2, 0)):
            im, x = r[t // 20].sum(a), ax[2 * k + j, i]
            x.imshow(im if j else im.T, cmap="magma", vmin=0, vmax=14, origin="lower"); x.set_xticks([]); x.set_yticks([])
        if k == 0:
            ax[0, i].set_title(f"t = {t}", color="w")
    ax[2 * k, 0].set_ylabel(label + "\n(sum over axis 2)", color="w", fontsize=8); ax[2 * k + 1, 0].set_ylabel("(sum over axis 0)", color="w", fontsize=8)
f.tight_layout(); f.savefig(sys.argv[2], dpi=100, facecolor=f.get_facecolor())
