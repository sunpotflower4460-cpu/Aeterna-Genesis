"""Registered runs (PLAN.json), each from t=0.   python run.py --out DIR [--only S] [--jobs 4]"""
import argparse, hashlib, json, os, subprocess, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage
import fields, common, lineage, tree

HERE = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()


def one(job):
    name, c, exe, out = job
    t0 = time.time()
    N, h, dim = c["N"], c["h"], c["dim"]
    sh = (N,) * 3 if dim == 3 else (1, N, N)
    with tempfile.TemporaryDirectory() as d:
        init = np.stack(fields.drop(N, c["amount"], seed=c["seed"], h=h, dim=dim)).astype(complex)
        init.tofile(d + "/i")
        r = subprocess.run([exe, d + "/i", d + "/o", *map(str, (*sh, .1, .2, c["W"], c["toff"], 20, c["T"], 4, 1, fields.G, 4, h))],
                           capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
        res = dict(case=name, params=c, returncode=r.returncode, stderr=r.stderr, init_sha256=sha(init.tobytes()))
        if r.returncode == 0:
            E = np.genfromtxt(d + "/o.csv", delimiter=",", names=True)
            res["energy"] = {k: [float("%.7g" % x) for x in E[k]] for k in E.dtype.names}
            res["final_sha256"] = sha(open(d + "/o.final", "rb").read())
            rho = np.memmap(d + "/o.rho", "f4", "r").reshape(-1, 2, *sh)
            if dim == 3:
                res["line_length"] = [round(sum(x["L"] for x in lineage.frame(f[2])) * h) for f in common.read_lines(d + "/o.lines")]
                for thr in (.3, .5) if c["seed"] % 2 else (.3,):
                    F = tree.frames(rho[:, 1], h, thr)
                    res["tree" if thr == .3 else "tree05"] = tree.tree(F)
                    res["pieces" if thr == .3 else "pieces05"] = [[(round(x["vol"]), round(x["amount"]), x["handles"], x["cavities"], x["where"]) for x in f] for f in F]
                if c.get("keep"):
                    np.savez_compressed(Path(out) / (name + ".fill.npz"), rho=np.clip(rho[:, 1] * 200, 0, 255).astype("u1"))
            else:
                res["pieces2d"] = [int((np.bincount(ndimage.label(x[1, 0] > .3)[0].ravel())[1:] >= 12).sum()) for x in rho]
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
        for r in ex.map(one, J): print(*r, flush=True)
