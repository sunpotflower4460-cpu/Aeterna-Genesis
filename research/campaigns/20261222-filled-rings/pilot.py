import sys, os, subprocess, json, numpy as np, tempfile
from concurrent.futures import ProcessPoolExecutor
import fields, common, lineage, shape
EXE = "/tmp/claude-0/s/151913330947/scratchpad/fill"
def run(p, q, W, T, g=.2, dt=.05, every=2, keep=0, toff=1e9, G=fields.G):
    N = p.shape[0]
    with tempfile.TemporaryDirectory() as d:
        np.stack([p, q]).astype(complex).tofile(d + "/i")
        r = subprocess.run([EXE, d + "/i", d + "/o", *map(str, (N, N, N, dt, g, W, toff, 20, T, every, 1, G, keep, 1))], capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
        assert r.returncode == 0, r.stderr
        fr = common.read_lines(d + "/o.lines"); E = np.genfromtxt(d + "/o.csv", delimiter=",", names=True)
        rho = np.fromfile(d + "/o.rho", "f4").reshape(-1, 2, N, N, N) if keep else None
    return fr, E, rho
def j(a):
    amt, m, W, R = a
    p, q = fields.ring(48, R, amt, m)
    fr, E, rho = run(p, q, W, 300, keep=50)
    L = [round(sum(c["L"] for c in lineage.frame(f[2]))) for f in fr[::10]]
    sh = [[(x["cells"], x["handles"]) for x in shape.report(r[1] > .3)] for r in rho]
    return a, "L", L, "N2 %.3f" % (E["N2"][-1] / max(E["N2"][0], 1e-9)), "filling (cells,handles)", sh
if __name__ == "__main__":
    J = [(a, m, W, 9) for W in (0, .6, -.6) for a, m in ((0, 0), (600, 0), (600, 3), (600, 6))]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(j, J): print(*r, flush=True)
