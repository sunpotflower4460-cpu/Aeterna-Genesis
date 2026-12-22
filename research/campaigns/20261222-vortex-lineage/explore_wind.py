"""EXPLORATION, made after reading the registered runs; it scores no prediction.
In 2D a vortex cannot be cut into two, so any rise in the count means a NEW pair was torn out of the fluid.
Where does that stop when the wind is weaker, and do 3D rings still live and divide there?
    python explore_wind.py SOLVER OUT.json"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import common, lineage


def one(j):
    exe, dim, W, seed = j
    sh = (1, 192, 192) if dim == 2 else (48, 48, 48)
    T = 600
    with tempfile.TemporaryDirectory() as d:
        common.white(sh, .01, seed).astype(complex).tofile(d + "/i")
        subprocess.run([exe, d + "/i", d + "/o", *map(str, (*sh, .1, .2, W, 1e9, 20, T, 2, 1, 0, 1))], check=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
        fr = [f for f in common.read_lines(d + "/o.lines") if f[0] >= 60]
        E = np.genfromtxt(d + "/o.csv", delimiter=",", names=True)
    r = dict(dim=dim, W=W, seed=seed, t=[f[0] for f in fr], n=[len(f[2]) for f in fr], A=E["A"][30:].round(3).tolist(), dens=E["dens"][30:].round(3).tolist())
    x = np.array(r["n"]); r["rise"] = int((x - np.minimum.accumulate(x)).max())
    if dim == 3:
        a = lineage.analyse(fr, sh)
        r.update(rings=a["rings"].tolist(), length=a["length"].round().tolist(), splits=int(sum(e[0] >= 300 and e[2] == "ring" for e in a["ev"]["split"])), full_turns=int(sum(c[-1] for c in a["cycles"])))
    return r


if __name__ == "__main__":
    jobs = [(sys.argv[1], d, W, s) for d in (3, 2) for W in (.5, .6, .7, .8, .9) for s in (11, 12)]
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(one, jobs))
    json.dump(R, open(sys.argv[2], "w"))
    for r in R:
        print(r["dim"], r["W"], r["seed"], "rise", r["rise"], "n", r["n"][::30], *( ("rings", r["rings"][::30], "L", [int(v) for v in r["length"][::30]], "splits", r["splits"], "turns", r["full_turns"]) if r["dim"] == 3 else ("A", r["A"][::60], "dens", min(r["dens"]))))
