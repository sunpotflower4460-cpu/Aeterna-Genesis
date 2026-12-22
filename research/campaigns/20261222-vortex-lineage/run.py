"""Run the registered cases (PLAN.json). Law and measurement: solver.c, lineage.py. All runs start at t=0.

    python run.py --out DIR [--only SUBSTRING] [--jobs 4]
"""
import argparse, gzip, hashlib, json, os, subprocess, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import common, lineage

HERE = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()


def initial(c):
    sh, s = tuple(c["shape"]), c["seed"]
    if c["start"] == "white":
        return common.white(sh, .01, s)
    if c["start"] == "still":
        return 1 + common.white(sh, .1, s)
    return common.pair(sh, 10, .02, s, bend=c["bend"])


def one(job):
    name, c, exe, out = job
    out = Path(out)
    t0 = time.time()
    with tempfile.TemporaryDirectory() as d:
        psi = initial(c).astype(complex)
        psi.tofile(d + "/i")
        a = [*c["shape"], c["dt"], c["gamma"], c["W"], c["toff"], 20, c["T"], 2, c["closed"], c["jet"], c["h"]]
        r = subprocess.run([exe, d + "/i", d + "/o", *map(str, a)], capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
        res = dict(case=name, params=c, returncode=r.returncode, stderr=r.stderr, init_sha256=sha(psi.tobytes()))
        if r.returncode == 0:
            raw = open(d + "/o.lines", "rb").read()
            res["lines_sha256"], res["final_sha256"] = sha(raw), sha(open(d + "/o.final", "rb").read())
            fr = common.read_lines(d + "/o.lines")
            E = np.genfromtxt(d + "/o.csv", delimiter=",", names=True)
            res["energy"] = {k: [float("%.6g" % x) for x in E[k]] for k in E.dtype.names}
            res["ambiguous"] = [f[1] for f in fr]
            res["n_curves"] = [len(f[2]) for f in fr]
            if c["shape"][0] > 1:
                an = lineage.analyse([f for f in fr if f[0] >= 60], c["shape"])
                res.update(t=an["t"].tolist(), rings=an["rings"].tolist(), through=an["through"].tolist(),
                           length=np.round(an["length"], 1).tolist(), cycles=an["cycles"],
                           events={k: [[float(x) if not isinstance(x, str) else x for x in e] for e in v] for k, v in an["ev"].items()},
                           ring_lengths=[[round(k["L"], 1) for k in f if k["ring"]] for f in an["F"]])
            if c.get("keep"):
                with open(out / (name + ".lines.gz"), "wb") as f:
                    f.write(gzip.compress(raw, 9, mtime=0))
    res["seconds"] = round(time.time() - t0, 1)
    (out / (name + ".json")).write_text(json.dumps(res))
    return name, res["returncode"], res["seconds"], (res.get("rings") or res.get("n_curves") or [None])[-1]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True); p.add_argument("--only", default=""); p.add_argument("--jobs", type=int, default=4)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    exe = str(Path(tempfile.mkdtemp()) / "solver")
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fno-finite-math-only", "-fopenmp", str(HERE / "solver.c"), "-o", exe, "-lm"], check=True)
    cases = json.loads((HERE / "PLAN.json").read_text())["cases"]
    jobs = [(n, c, exe, a.out) for n, c in cases.items() if a.only in n and not (Path(a.out) / (n + ".json")).exists()]
    with ProcessPoolExecutor(a.jobs) as ex:
        for r in ex.map(one, jobs):
            print(*r, flush=True)
