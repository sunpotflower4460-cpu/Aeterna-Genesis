"""Figure for T1 (written before the runs finished; only draws what run.py saved).
python render.py RUNDIR OUT.png"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
plt.rcParams["font.family"] = "IPAGothic"
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
GOLD, BLUE = "#c8962e", "#3d63d8"


def main(rundir, out):
    rundir = Path(rundir)
    res = json.loads((HERE / "analysis" / "results.json").read_text())["runs"]
    seed = 151201
    fig = plt.figure(figsize=(13, 7.6), dpi=110)
    gs = fig.add_gridspec(3, 6, height_ratios=[1, 1, 1.05], hspace=0.3, wspace=0.12)
    times = [0, 100, 300, 1000, 3000]
    for row, (space, col) in enumerate((("torus", GOLD), ("box", BLUE))):
        d = np.load(rundir / f"{space}-3d-n48-s{seed}.npz")
        for j, tt in enumerate(times):
            k = int(np.argmin(np.abs(d["snap_t"] - tt)))
            ax = fig.add_subplot(gs[row, j])
            ax.imshow(d["snap_v"][k].T, origin="lower", cmap="magma", vmin=0, vmax=6)
            ax.set_xticks([]); ax.set_yticks([])
            if row == 0:
                ax.set_title(f"t = {int(d['snap_t'][k])}", fontsize=10)
            if j == 0:
                ax.set_ylabel({"torus": "トーラスの空間", "box": "壁の箱"}[space], fontsize=11, color=col)
        ax = fig.add_subplot(gs[row, 5])
        ax.imshow(d["snap_rho"][-1].T, origin="lower", cmap="viridis", vmin=0, vmax=1.2)
        ax.set_xticks([]); ax.set_yticks([])
        if row == 0:
            ax.set_title("最後の密度（真ん中の面）", fontsize=9)
    ax = fig.add_subplot(gs[2, :3])
    for space, col in (("torus", GOLD), ("box", BLUE)):
        d = np.load(rundir / f"{space}-3d-n48-s{seed}.npz")
        ax.plot(d["t"], np.maximum(d["vort"], 1e-6), color=col, lw=2, label={"torus": "トーラス：渦の割合", "box": "箱：渦の割合"}[space])
        ax.plot(d["t"], d["nbar"] * 0.1, color=col, lw=1.2, ls="--", label={"torus": "トーラス：密度 ×0.1", "box": "箱：密度 ×0.1"}[space])
    ax.set_yscale("log"); ax.set_xscale("symlog", linthresh=100)
    ax.set_xlabel("時間"); ax.set_ylim(1e-6, 1); ax.set_xlim(0, 3000)
    ax.legend(fontsize=8, frameon=False, loc="center left")
    ax.set_title(f"3D 48³ seed {seed}：渦の割合（実線）と物質の満ち方（破線）", fontsize=10)
    ax = fig.add_subplot(gs[2, 3:])
    seeds = sorted({int(k.split("-s")[-1]) for k in res if "3d-n48" in k})
    x = np.arange(len(seeds))
    tl_t = [res[f"torus-3d-n48-s{s}"]["t_last"] for s in seeds]
    tl_b = [res[f"box-3d-n48-s{s}"]["t_last"] for s in seeds]
    ax.bar(x - 0.2, tl_t, 0.38, color=GOLD, label="トーラス")
    ax.bar(x + 0.2, tl_b, 0.38, color=BLUE, label="箱")
    for i, s in enumerate(seeds):
        w = res[f"torus-3d-n48-s{s}"].get("wind_end")
        if res[f"torus-3d-n48-s{s}"].get("nonzero_winding"):
            ax.text(i - 0.2, tl_t[i] + 40, "巻き\n" + ",".join(str(v) for v in w), ha="center", fontsize=7)
    ax.set_xticks(x, [str(s)[-2:] for s in seeds]); ax.set_xlabel("seed（下 2 桁）")
    ax.set_ylabel("渦が最後に見えた時間", labelpad=2); ax.yaxis.set_label_position("right"); ax.yaxis.tick_right(); ax.axhline(3000, color="#888", lw=0.8, ls=":")
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    ax.set_title("3D：渦が消えるまで（3000 は最後まで残った）と、残った巻き", fontsize=10)
    fig.suptitle("T1　同じ法則・同じ始め方で、空間の形だけを変える（上 2 段：渦の線を上から見た影）", fontsize=12)
    fig.savefig(out, bbox_inches="tight")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
