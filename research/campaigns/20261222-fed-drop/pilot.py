"""Pilot, read before the plan was fixed.   python pilot.py EXE N T arm..."""
import sys, os, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../20261222-filled-rings"))
import fields, tree, wrap
# name: closed gamma2 m2 W W2
ARM = dict(old=(1, 0, 1, .7, 0), calmfed=(2, .2, 1.1, 0, 0), both0=(2, .2, 1.0, .7, .7), both1=(2, .2, 1.1, .7, .7), both2=(2, .2, 1.2, .7, .7),
           push0=(2, 0, 1, .7, 0), rest1=(2, .2, 1.1, .7, 0), rest2=(2, .2, 1.2, .7, 0), rest0=(2, .2, 1.03, .7, 0),
           s15=(2, .02, 1.15, .7, 0), s20=(2, .02, 1.2, .7, 0), s30=(2, .02, 1.3, .7, 0), s40=(2, .02, 1.4, .7, 0), c20=(2, .02, 1.2, 0, 0), c30=(2, .02, 1.3, 0, 0))


def one(j):
    exe, N, T, a, amount, seed = j
    cl, g2, m2, W, W2 = ARM[a]
    with tempfile.TemporaryDirectory() as d:
        np.stack(fields.drop(N, amount, seed=seed)).astype(complex).tofile(d + "/i")
        subprocess.run([exe, d + "/i", d + "/o", *map(str, (N, N, N, .1, .2, W, 1e9, 20, T, 20, cl, fields.G, 20, 1, g2, m2, W2, 1e9))], check=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
        rho = np.memmap(d + "/o.rho", "f4", "r").reshape(-1, 2, N, N, N)
        o = []
        for f in tree.frames(rho[:, 1]):
            o.append([(round(x["vol"]), "WRAP" if any(wrap.unfold(x["mask"])[0]) else x["handles"], x["cavities"]) for x in f])
    return a, amount, seed, o


if __name__ == "__main__":
    J = [(sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), a, int(os.environ.get("AMOUNT", 1000)), 1) for a in sys.argv[4:]]
    with ProcessPoolExecutor(4) as ex:
        for a, am, s, o in ex.map(one, J):
            print("==", a, am, s, flush=True)
            [print("  ", 20 * i, x) for i, x in enumerate(o)]
