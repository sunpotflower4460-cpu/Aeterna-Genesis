"""main.py jobs [prefix] : runs PLAN.json, untouched after t = 0. Finished runs are skipped."""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pilotr, rhythm
H = Path(__file__).resolve().parent
def one(a):
    k, c = a; t0 = time.time(); P = {**json.loads((H / "PLAN.json").read_text())["law"], **c}; n = P.get("n", 48); h = 28.8 / 48 * 48 / n if k[:5] != "plain" else .6
    O = rhythm.grow(P, c["seed"], 400, n=n, h=h, soap=k[:5] != "plain"); r = dict(case=k, params=P, tracks=[])
    if k[:5] == "plain":
        X = np.array([o[1] for o in O]); L = dict(t0=60, life=340, y=[1.] * 86, mask=np.ones(X.shape[1:], bool), kind=0); O = [(np.full_like(o[0], 200), *o[1:]) for o in O]; r["field"] = pilotr.beat(O, L, 4)
    else:
        for x in pilotr.follow(O, P, 4):
            if x["life"] < 60 and not (x["kind"] == 1 and x["t0"] <= 100): x.pop("mask"); continue
            m = x["mask"]; v = np.argwhere(m); x["at"] = [round(float(q), 2) for q in np.angle(np.exp(2j * np.pi * v / n).mean(0)) * 48 / 2 / np.pi % 48]; x["turning"] = pilotr.beat(O, x, 4) if len(x["y"]) >= 40 else None; x.pop("mask"); r["tracks"].append(x)
    r["seconds"] = round(time.time() - t0); (H / "evidence" / f"{k}.json").write_text(json.dumps(r)); return r
if __name__ == "__main__":
    pre = sys.argv[2] if len(sys.argv) > 2 else ""; (H / "evidence").mkdir(exist_ok=True); C = json.loads((H / "PLAN.json").read_text())["cases"]
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        for r in ex.map(one, [(k, c) for k, c in C.items() if k.startswith(pre) and not (H / "evidence" / f"{k}.json").exists()]): print(r["case"], r["seconds"], len(r["tracks"]), flush=True)
