"""Fields of the recorded division (20261222-vortex-lineage, wind-s222201, t=228..246): is each ring a torus?"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, "../20261222-vortex-lineage")
import common, lineage, shape


def one(j):
    exe, T = j
    with tempfile.TemporaryDirectory() as d:
        common.white((64,) * 3, .01, 222201).astype(complex).tofile(d + "/i")
        subprocess.run([exe, d + "/i", d + "/o", *map(str, (64, 64, 64, .1, .2, .9, 1e9, 20, T, T, 1, 0, 1))], check=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
        psi = np.fromfile(d + "/o.final", complex).reshape((64,) * 3)
        cur = lineage.frame(common.read_lines(d + "/o.lines")[-1][2])
    out = []
    for thr in (.2, .3, .4):
        P = shape.report(np.abs(psi) ** 2 < thr)
        for c in cur:
            if not c["ring"]:
                continue
            q = tuple((np.rint(c["p"]).astype(int) % 64).T)
            best = max(P, key=lambda p: p["mask"][q].mean(), default=None)
            if best is not None:
                near = sum(best["mask"][tuple((np.rint(o["p"]).astype(int) % 64).T)].mean() > .3 for o in cur)
                out.append(dict(t=T, thr=thr, L=round(c["L"]), covered=round(float(best["mask"][q].mean()), 2), curves_in_piece=int(near), handles=best["handles"], cavities=best["cavities"]))
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        R = sum(ex.map(one, [(sys.argv[1], T) for T in (228, 234, 246)]), [])
    json.dump(R, open("exploration/torus-check.json", "w"), indent=0)
    for r in R:
        print(r)
