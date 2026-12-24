"""scout.py : what is left when the pumped material has calmed down? n=48, L=48 coarse look. One line per white."""
import sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "20261224-same-ring")]
import run
from pilotr import tori, donut
from light import *
BASE = dict(d=.06, g0=2.11, a0=2., be=10., cg=5., cq=5., S0=3., cs=.05, noise=1e-3)
def lumps(I, th): return [(int(q["handles"]), bool(tori.wraps(q["mask"])), int(q["mask"].sum())) for q in tori.shape.report(I > th, 20)]
def one(a):
    k, c, T = a; t0 = time.time(); bk = []; O = grow({**BASE, **c}, c.get("seed", 1), T, n=int(c.get("n", 48)), every=T / 8, book=bk); z = np.array(bk); j = [np.abs(z[:, 0] - t).argmin() for t in np.linspace(0, T, 9)[1:]]
    return k, round(time.time() - t0), "mean light", z[j, 1].round(3).tolist(), "max", z[j, 2].round(1).tolist(), "G", z[j, 3].round(2).tolist(), "bright", [lumps(o[0], 2.)[:5] for o in O[2::2]], "dark", [lumps(-o[0], -2.)[:7] for o in O[2::2]]
if __name__ == "__main__":
    A = [(f"g{g} d{d} S0 {S} cs.5", dict(g0=g, d=d, S0=S, cs=.5), 300) for S in (6.5, 7.5, 9.) for g, d in ((2.09, .06), (2.11, .06), (2.13, .06), (2.11, .15))]
    J = A
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        for r in ex.map(one, J): print(*r, flush=True)
