"""main.py DIR jobs [prefix] : runs PLAN.json, untouched. Finished runs are skipped, broken-off ones go on."""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import push, fate
H = Path(__file__).resolve().parent; PLAN, EV = os.environ.get("PLAN", "PLAN.json"), os.environ.get("EV", "evidence")   # PLAN=PLAN2.json EV=evidence2 for the second plan
def one(a):
    k, c, D = a; t0 = time.time(); F, P = push.grow(f"{D}/{k}", c["mean"], c["b"], c["seed"], c["T"], hseed=c["hseed"], n=c.get("n", 48), h=c.get("h", .6), every=c.get("every", 20)); r = dict(case=k, params=c, frames=len(F), rings=fate.fate(F, P, c.get("every", 20)), fill=round(float((F[-1] > 100).mean()), 4), seconds=round(time.time() - t0)); (H / EV / f"{k}.json").write_text(json.dumps(r)); return r
if __name__ == "__main__":
    D = sys.argv[1]; pre = sys.argv[3] if len(sys.argv) > 3 else ""; os.makedirs(D, exist_ok=True); (H / EV).mkdir(exist_ok=True); C = json.loads((H / PLAN).read_text())["cases"]
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:
        for r in ex.map(one, [(k, c, D) for k, c in C.items() if k.startswith(pre) and not (H / EV / f"{k}.json").exists()]): print(r["case"], r["seconds"], len(r["rings"]), flush=True)
