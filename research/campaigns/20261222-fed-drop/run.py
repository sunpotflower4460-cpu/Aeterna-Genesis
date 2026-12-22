"""Registered runs (PLAN.json), each from t=0.   python run.py --out DIR [--only S] [--jobs 4]"""
import argparse, hashlib, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "20261222-filled-rings"))
import fields, tree, wrap  # noqa: E402
sha = lambda b: hashlib.sha256(b).hexdigest()


def follow(rho, h, thr):
    """family tree; a piece that runs through the periodic box gets holes = -9 (not a torus, not a free body)"""
    F, pieces = tree.frames(rho, h, thr), []
    for f in F:
        row = []
        for x in f:
            w, u = wrap.unfold(x["mask"])
            if any(w):
                x["handles"], x["cavities"] = -9, 0
            row.append((round(x["vol"]), round(x["amount"]), x["handles"], x["cavities"], [int(a) + 1 for a in np.ptp(u, 0)]))
        pieces.append(row)
    return pieces, tree.tree(F)


def one(job):
    name, c, exe, out = job
    t0, N, h, dim = time.time(), c["N"], c["h"], c["dim"]
    sh = (N,) * 3 if dim == 3 else (1, N, N)
    with tempfile.TemporaryDirectory() as d:
        init = np.stack(fields.drop(N, c["amount"], seed=c["seed"], h=h, dim=dim)).astype(complex)
        init.tofile(d + "/i")
        r = subprocess.run([exe, d + "/i", d + "/o", *map(str, (*sh, c["dt"], .2, c["W"], 1e9, 20, c["T"], 4, 2, fields.G, 4, h, c["gamma2"], c["m2"], 0, c["tfeed"]))],
                           capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
        res = dict(case=name, params=c, returncode=r.returncode, stderr=r.stderr, init_sha256=sha(init.tobytes()))
        if r.returncode == 0:
            E = np.genfromtxt(d + "/o.csv", delimiter=",", names=True)
            res["N2"] = [float("%.6g" % x) for x in E["N2"]]
            res["final_sha256"] = sha(open(d + "/o.final", "rb").read())
            rho = np.memmap(d + "/o.rho", "f4", "r").reshape(-1, 2, *sh)
            if dim == 3:
                for thr, k in ((.3, ""), (.5, "05")):
                    res["pieces" + k], res["tree" + k] = follow(rho[:, 1], h, thr)
                if c.get("keep"):
                    np.savez_compressed(Path(out) / (name + ".npz"), rho=np.clip(rho[::5, 1] * 200, 0, 255).astype("u1"))
            else:
                res["pieces2d"] = [int((np.bincount(ndimage.label(np.pad(x[1, 0], 0) > .3)[0].ravel())[1:] >= 12).sum()) for x in rho]
    res["seconds"] = round(time.time() - t0, 1)
    (Path(out) / (name + ".json")).write_text(json.dumps(res))
    return name, res["returncode"], res["seconds"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--out", required=True); p.add_argument("--only", default=""); p.add_argument("--jobs", type=int, default=4)
    a = p.parse_args(); os.makedirs(a.out, exist_ok=True)
    exe = str(Path(tempfile.mkdtemp()) / "solver")
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fno-finite-math-only", "-fopenmp", str(HERE / "solver.c"), "-o", exe, "-lm"], check=True)
    J = [(n, c, exe, a.out) for n, c in json.loads((HERE / "PLAN.json").read_text())["cases"].items() if a.only in n and not (Path(a.out) / (n + ".json")).exists()]
    with ProcessPoolExecutor(a.jobs) as ex:
        for r in ex.map(one, J):
            print(*r, flush=True)
