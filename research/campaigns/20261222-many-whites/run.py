"""python run.py DIR [--only TEXT] [--jobs 4]     (3D first; --flat for the 2D runs). One json per run in evidence/."""
import argparse, hashlib, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import tori
HERE = Path(__file__).resolve().parent


def lives(q, T, every):
    out = []
    for t in q["tracks"]:
        half = t["cells"][len(t["cells"]) // 2:]
        if t["t1"] >= T - every - 1e-6 and t["life"] >= T / 4 and max(half) / min(half) < 1.1: out.append(t)
    return out


def one(a):
    name, c, D = a; o = f"{D}/{name}"; t0 = time.time(); n = c["n"]
    head = [sys.executable, str(HERE / "spectral.py")] if c["law"] in ("oil", "soap", "active") else [f"{D}/whites"]
    env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    if c.get("flat"): env["FLAT"] = "1"
    r = subprocess.run([*head, c["law"], o, *map(str, (n, c["h"], c["dt"], c["T"], c["every"], c["seed"], c["noise"], *c["p"]))], env=env, capture_output=True, text=True)
    F = np.fromfile(o + ".core", "u1").reshape(-1, 1 if c.get("flat") else n, n, n); csv = np.genfromtxt(o + ".csv", delimiter=",", names=True); csv = csv[:len(F)]
    res = dict(case=name, params=c, returncode=r.returncode, stderr=r.stderr[-300:], frames=len(F), fill=[round(float((f > 100).mean()), 4) for f in F], norm=[float("%.4g" % v) for v in csv["norm"]], x1=[float("%.4g" % v) for v in csv["x1"]], core_sha256=hashlib.sha256(F.tobytes()).hexdigest())
    if c.get("flat"):
        from scipy import ndimage
        res["pieces"] = [int(ndimage.label(f[0] > 100)[1]) for f in F]
    else:
        q = tori.follow(F, c["every"]); L = lives(q, c["T"], c["every"])
        res.update(pieces=q["pieces"], tori=q["tori"], tracks=q["tracks"][:40], n_tracks=len(q["tracks"]), born=sum(t["life"] > 0 for t in q["tracks"]), lives_on=L)
    if not name.endswith("01") and not res.get("lives_on"): os.remove(o + ".core")
    if not name.startswith(("twofluid", "arrow")) and os.path.exists(o + ".final"): os.remove(o + ".final")
    res["seconds"] = round(time.time() - t0); (HERE / "evidence" / f"{name}.json").write_text(json.dumps(res)); return res


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("dir"); p.add_argument("--only", default=""); p.add_argument("--jobs", type=int, default=4); p.add_argument("--flat", action="store_true"); a = p.parse_args()
    os.makedirs(a.dir, exist_ok=True); (HERE / "evidence").mkdir(exist_ok=True)
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fno-finite-math-only", str(HERE / "whites.c"), "-o", a.dir + "/whites", "-lm"], check=True)
    P = json.loads((HERE / "PLAN.json").read_text())["flat" if a.flat else "cases"]
    todo = [(k, c, a.dir) for k, c in P.items() if a.only in k and not (HERE / "evidence" / f"{k}.json").exists()]
    with ProcessPoolExecutor(a.jobs) as ex:
        for r in ex.map(one, todo):
            print(r["case"], r["returncode"], f'{r["seconds"]}s', "pieces end", r["pieces"][-1], *(("born", r["born"], "longest", r["tracks"][0]["life"] if r["tracks"] else 0, "LIVES ON" if r["lives_on"] else "") if "born" in r else ()), flush=True)
