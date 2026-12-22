"""python run.py DIR [--flat]   3D first. Uses tori.py and the lives-on rule of 20261222-many-whites unchanged."""
import hashlib, importlib.util, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; OLD = HERE.parent / "20261222-many-whites"; sys.path.insert(0, str(OLD))
import tori
_s = importlib.util.spec_from_file_location("old_run", OLD / "run.py"); old = importlib.util.module_from_spec(_s); _s.loader.exec_module(old)


def breathes(cells):
    y = np.log(np.array(cells, float)); m = len(y)
    if m < 12: return None
    x = np.arange(m); y = y - np.polyval(np.polyfit(x, y, 1), x); P = np.abs(np.fft.rfft(y * np.hanning(m))) ** 2; P[0] = 0; k = int(P.argmax())
    return dict(yes=bool(k >= 3 and y.std() > .02 and P[max(k - 1, 0):k + 2].sum() > .5 * P.sum()), turns=k, spread=round(float(y.std()), 4), share=round(float(P[max(k - 1, 0):k + 2].sum() / max(P.sum(), 1e-30)), 3))


def one(a):
    name, c, D = a; o = f"{D}/{name}"; n = c["n"]; t0 = time.time(); law = c["law"]
    head = [sys.executable, str(OLD / "spectral.py")] if law == "active" else [f"{D}/whites" if law == "cgl" else f"{D}/fed"]
    env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", **({"FLAT": "1"} if c.get("flat") else {})}
    r = subprocess.run([*head, law, o, *map(str, (n, c["h"], c["dt"], c["T"], c["every"], c["seed"], c["noise"], *c["p"]))], env=env, capture_output=True, text=True)
    F = np.fromfile(o + ".core", "u1"); size = n * n * (1 if c.get("flat") else n); F = F[:len(F) // size * size].reshape(-1, *((n, n) if c.get("flat") else (n,) * 3))
    csv = np.genfromtxt(o + ".csv", delimiter=",", names=True)[:len(F)]
    res = dict(case=name, params=c, returncode=r.returncode, stderr=r.stderr[-300:], frames=len(F), series={k: [float("%.5g" % v) for v in csv[k]] for k in csv.dtype.names}, core_sha256=hashlib.sha256(F.tobytes()).hexdigest(), sides={})
    for side in ("stuff", "inverse") if law in ("boil", "fuel") else ("stuff",):
        G = F if side == "stuff" else 200 - np.minimum(F, 200); fill = [round(float((f > 100).mean()), 4) for f in G]
        if c.get("flat"):
            from scipy import ndimage
            res["sides"][side] = dict(fill=fill, pieces=[int(ndimage.label(f > 100)[1]) for f in G]); continue
        q = tori.follow(G, c["every"])
        for t in q["tracks"]: t["breath"] = breathes(t["cells"])
        res["sides"][side] = dict(fill=fill, pieces=q["pieces"], tori=q["tori"], tracks=q["tracks"][:40], n_tracks=len(q["tracks"]), born=sum(t["life"] > 0 for t in q["tracks"]), lives_on=old.lives(q, c["T"], c["every"]))
    if not name.endswith("01") and not any(s.get("lives_on") for s in res["sides"].values()): os.remove(o + ".core")
    res["seconds"] = round(time.time() - t0); (HERE / "evidence" / f"{name}.json").write_text(json.dumps(res)); return res


if __name__ == "__main__":
    D = sys.argv[1]; flat = "--flat" in sys.argv; os.makedirs(D, exist_ok=True); (HERE / "evidence").mkdir(exist_ok=True)
    for src, exe in ((HERE / "fed.c", "fed"), (OLD / "whites.c", "whites")): subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fno-finite-math-only", "-w", str(src), "-o", f"{D}/{exe}", "-lm"], check=True)
    todo = [(k, c, D) for k, c in json.loads((HERE / "PLAN.json").read_text())["flat" if flat else "cases"].items() if not (HERE / "evidence" / f"{k}.json").exists()]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one, todo):
            print(r["case"], r["returncode"], f'{r["seconds"]}s', *(f'{k}: pieces {s["pieces"][-1:]} ' + (f'born {s["born"]} longest {s["tracks"][0]["life"] if s["tracks"] else 0} breathing {sum(bool(t["breath"] and t["breath"]["yes"]) for t in s["tracks"])} {"LIVES ON" if s["lives_on"] else ""}' if "born" in s else "") for k, s in r["sides"].items()), flush=True)
