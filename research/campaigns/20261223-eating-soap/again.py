"""again.py DIR jobs : runs PLAN2.json with the better solver (second.py), dt .05, untouched. evidence2/. Finished runs are skipped, broken-off ones go on."""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import run, second  # run before eat's path change
H = Path(__file__).resolve().parent
def one(a):
    k, c, D = a; t0 = time.time(); F, E = second.grow2(f"{D}/{k}", c["white"], c["mean"], c["kd"], c["T"], 5, c["seed"], c["dt"]); r = dict(case=k, params=c, frames=len(F), curve=E[::4], fill=[round(float((f > 100).mean()), 4) for f in F[::4]]); r.update(run.read(F, c["T"], 5), fates=run.fates(F, 5), seconds=round(time.time() - t0)); (H / "evidence2" / f"{k}.json").write_text(json.dumps(r)); return r
if __name__ == "__main__":
    D = sys.argv[1]; os.makedirs(D, exist_ok=True); (H / "evidence2").mkdir(exist_ok=True); C = json.loads((H / "PLAN2.json").read_text())["cases"]
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:
        for r in ex.map(one, [(k, c, D) for k, c in C.items() if not (H / "evidence2" / f"{k}.json").exists()]): print(r["case"], r["seconds"], "born", r["n_first"], "kept", r["n_kept"], flush=True)
