"""After the runs: run.py counted the 2D pieces without joining the box edges. Same runs again (final_sha256 must
agree), counted on the periodic box.   python recount2d.py DIR -> analysis/flat2d.json"""
import hashlib, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "20261222-filled-rings"))
import fields  # noqa: E402


def pieces(m, least=12):
    lab, n = ndimage.label(m)
    p = list(range(n + 1))

    def f(x):
        while p[x] != x:
            x = p[x]
        return x
    for A, B in ((lab[0], lab[-1]), (lab[:, 0], lab[:, -1])):
        for a, b in zip(A, B):
            if a and b:
                p[f(a)] = f(b)
    size = np.bincount(np.array([f(i) for i in range(n + 1)])[lab].ravel(), minlength=n + 1)
    return int((size[1:] >= least).sum())


def one(job):
    name, c, exe, old = job
    N = c["N"]
    with tempfile.TemporaryDirectory() as d:
        np.stack(fields.drop(N, c["amount"], seed=c["seed"], h=c["h"], dim=2)).astype(complex).tofile(d + "/i")
        subprocess.run([exe, d + "/i", d + "/o", *map(str, (1, N, N, c["dt"], .2, c["W"], 1e9, 20, c["T"], 4, 2, fields.G, 4, c["h"], c["gamma2"], c["m2"], 0, c["tfeed"]))],
                       check=True, capture_output=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
        rho = np.memmap(d + "/o.rho", "f4", "r").reshape(-1, 2, N, N)
        return name, dict(same_final=hashlib.sha256(open(d + "/o.final", "rb").read()).hexdigest() == old["final_sha256"], registered_count=old["pieces2d"],
                          periodic_count=[pieces(x[1] > .3) for x in rho], amount=old["N2"][::20]), np.array(rho[::10, 1])


if __name__ == "__main__":
    src, exe = Path(sys.argv[1]), str(Path(tempfile.mkdtemp()) / "solver")
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fno-finite-math-only", "-fopenmp", str(HERE / "solver.c"), "-o", exe, "-lm"], check=True)
    J = [(n, c, exe, json.loads((src / (n + ".json")).read_text())) for n, c in json.loads((HERE / "PLAN.json").read_text())["cases"].items() if c["dim"] == 2]
    with ThreadPoolExecutor(4) as ex:
        R = list(ex.map(one, J))
    (HERE / "analysis/flat2d.json").write_text(json.dumps({n: r for n, r, _ in R}, indent=1))
    np.savez_compressed(src / "flat.npz", **{n: np.clip(x * 200, 0, 255).astype("u1") for n, _, x in R if n.endswith("224101")})
    for n, r, _ in R:
        print(n, r["same_final"], r["registered_count"][::10], r["periodic_count"][::10], [round(x) for x in r["amount"]])
