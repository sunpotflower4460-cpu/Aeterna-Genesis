"""run.py JOBS pilot|PLAN.json-prefix : same law as 20261223-breath/PLAN.json, only the white's noise in the chemistry (noise) is weaker. Same soap seed, other chemistry seed (hseed). Untouched after t = 0. Finished runs are skipped."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; B = H.parent / "20261223-breath"; sys.path.insert(0, str(B))
import pilotr, rhythm
LAW = json.loads((B / "PLAN.json").read_text())["law"]
def one(a):
    k, c, d = a; t0 = time.time(); P = {**LAW, **c}; n = P.get("n", 48); O = rhythm.grow(P, c["seed"], 400, n=n, h=28.8 / n); r = dict(case=k, params=P, tracks=[])
    for x in pilotr.follow(O, P, 4):
        if x["life"] < 60 and not (x["kind"] == 1 and x["t0"] <= 100): continue
        m = x["mask"]; v = np.argwhere(m); x["at"] = [round(float(q), 2) for q in np.angle(np.exp(2j * np.pi * v / n).mean(0)) * 48 / 2 / np.pi % 48]; x["turning"] = pilotr.beat(O, x, 4) if len(x["y"]) >= 40 else None; x.pop("mask"); r["tracks"].append(x)
    r["seconds"] = round(time.time() - t0); (H / d / f"{k}.json").write_text(json.dumps(r)); return r
def cases(w):
    if w == "pilot": return "pilots", {f"p-{s}-{no}-{h}": dict(seed=s, hseed=h, noise=no) for no in (.03, .1, .01) for s in (225001, 225002) for h in (1, 2, 3)}
    return "evidence", {k: c for k, c in json.loads((H / "PLAN.json").read_text())["cases"].items() if k.startswith(w)}
if __name__ == "__main__":
    d, C = cases(sys.argv[2] if len(sys.argv) > 2 else ""); (H / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        for r in ex.map(one, [(k, c, d) for k, c in C.items() if not (H / d / f"{k}.json").exists()]): print(r["case"], r["seconds"], [(x["at"], x["turning"]["C"], x["turning"]["swing"], x["turning"]["turns"]) for x in r["tracks"] if x["kind"] == 1 and x["turning"] and x["t0"] <= 100 and x["t0"] + x["life"] >= 400], flush=True)
