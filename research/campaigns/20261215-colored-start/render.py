"""Figure for T6 (written before its runs; draws what run.py saved). python render.py RUNDIR OUT.png"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
plt.rcParams["font.family"] = "IPAGothic"

COL = {"white": "#8a8a8a", "coloured": "#c8962e", "linear": "#3d63d8"}
LAB = {"white": "白（全部の色）から", "coloured": "育つ色を抜いて", "linear": "抜いて・非線形なし（対照）"}


def main(rundir, out):
    rundir = Path(rundir)
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.5), dpi=110)
    for col, (dim, n) in enumerate(((3, 48), (2, 256))):
        for st in ("white", "coloured", "linear"):
            for i, s in enumerate((151301, 151303, 151307, 151309)):
                f = rundir / f"{st}-{dim}d-n{n}-s{s}.npz"
                if not f.exists():
                    continue
                d = np.load(f)
                kw = dict(color=COL[st], lw=1.6 if i == 0 else 0.7, alpha=1 if i == 0 else 0.6,
                          label=LAB[st] if i == 0 else None)
                axes[0, col].plot(d["t"], np.maximum(d["band"], 1e-18), **kw)
                if st != "linear":
                    axes[1, col].plot(d["t"], d["nbar"], **kw)
        ax = axes[0, col]
        ax.set_yscale("log"); ax.set_xlim(0, 600); ax.set_ylim(1e-18, 10)
        ax.set_title(f"{dim}D：法則が育てる色の強さ（4 seed）", fontsize=10)
        ax.set_xlabel("時間"); ax.legend(fontsize=8, frameon=False)
        ax = axes[1, col]
        ax.set_xscale("symlog", linthresh=100); ax.axhline(0.9, color="#bbb", lw=0.8, ls=":")
        ax.set_title(f"{dim}D：物質の満ち方（平均の密度）", fontsize=10)
        ax.set_xlabel("時間"); ax.legend(fontsize=8, frameon=False)
    fig.suptitle("T6　白から始めないと育たないか", fontsize=12)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
