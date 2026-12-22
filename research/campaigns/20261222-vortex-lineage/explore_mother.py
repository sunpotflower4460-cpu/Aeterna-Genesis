"""EXPLORATION, made after reading the registered runs; it scores no prediction.
One vortex ring is PLACED alone (radius R, its axis tilted from the wind by `tilt` degrees) with a little noise.
Nothing else is in the box, so whatever divides, divides by itself.
    python explore_mother.py SOLVER OUT.json"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import common, lineage


def mother(N, R, tilt, seed, noise=.02):
    a = np.deg2rad(tilt)
    e = np.array([np.sin(a), 0, np.cos(a)])            # axis
    x = np.stack(np.meshgrid(*[np.arange(N) + 0.0] * 3, indexing="ij"), -1) - (N / 2 - .37)
    z = x @ e
    rho = np.sqrt(np.maximum((x ** 2).sum(-1) - z ** 2, 0)) - R
    f = np.arctan2(z, rho) - np.arctan2(z, rho + 2 * R)
    d = np.hypot(rho, z)
    return d / np.sqrt(d * d + 2) * np.exp(1j * SIGN * f) + common.white((N,) * 3, noise, seed)


SIGN = 1   # sense for which the wind along +z feeds a ring at tilt 0


def one(j):
    exe, tilt, seed, W = j
    N, T = 64, 240
    with tempfile.TemporaryDirectory() as d:
        mother(N, 10, tilt, seed).astype(complex).tofile(d + "/i")
        subprocess.run([exe, d + "/i", d + "/o", *map(str, (N, N, N, .1, .2, W, 1e9, 20, T, 2, 1, 0, 1))], check=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
        fr = common.read_lines(d + "/o.lines")
    a = lineage.analyse(fr, (N,) * 3)
    contact = min([e[0] for k in ("exchange", "merge") for e in a["ev"][k]], default=None)
    thru = next((float(t) for t, k in zip(a["t"], a["through"]) if k), None)
    return dict(tilt=tilt, seed=seed, W=W, rings=a["rings"].tolist(), through=a["through"].tolist(), length=np.round(a["length"]).tolist(),
                splits=[[float(e[0]), e[2], round(e[3]), round(e[4])] for e in a["ev"]["split"]], first_contact=None if contact is None else float(contact),
                first_wrapped=thru, full_turns=sum(c[-1] for c in a["cycles"]), born=[[round(x, 1) if isinstance(x, float) else x for x in c] for c in a["cycles"]])


if __name__ == "__main__":
    jobs = [(sys.argv[1], t, s, .9) for t in (0, 45, 90, 135) for s in (1, 2)] + [(sys.argv[1], 90, 1, 0.0)]
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(one, jobs))
    json.dump(R, open(sys.argv[2], "w"))
    for r in R:
        print(r["tilt"], r["seed"], "W", r["W"], "rings", r["rings"][::10], "L", r["length"][::10], "splits", r["splits"][:8], "contact", r["first_contact"], "wrap", r["first_wrapped"], "turns", r["full_turns"])
