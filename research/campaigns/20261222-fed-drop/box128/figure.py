"""The first fed128 run.   python figure.py DIR rings.png"""
import sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
r = np.load(sys.argv[1] + "/fed128-s224201.npz")["rho"].astype(float) / 200
T = [0, 120, 180, 240, 300, 320, 340]
f, ax = plt.subplots(2, len(T), figsize=(15, 4.7), facecolor="#0b0e14")
for i, t in enumerate(T):
    for j, a in enumerate((2, 0)):
        im = r[t // 20].sum(a)
        # side view: shifted along the periodic wind axis so that the drop sits in the middle (display only)
        if j:
            c = np.angle((im.sum(0) * np.exp(2j * np.pi * np.arange(im.shape[1]) / im.shape[1])).sum()) / 2 / np.pi * im.shape[1]
            im = np.roll(im, im.shape[1] // 2 - round(c), 1)
        ax[j, i].imshow(im if j else im.T, cmap="magma", vmin=0, vmax=9, origin="lower"); ax[j, i].set_xticks([]); ax[j, i].set_yticks([])
    ax[0, i].set_title(f"t = {t}", color="w")
ax[0, 0].set_ylabel("along the wind", color="w"); ax[1, 0].set_ylabel("from the side", color="w")
f.tight_layout(); f.savefig(sys.argv[2], dpi=120, facecolor=f.get_facecolor())
