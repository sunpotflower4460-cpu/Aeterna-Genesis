"""runner of 20270107-slow-soap + time-mean fields in DIR/*.npz.  go.py PLAN DIR JOBS [HOW MANY] : cases -> DIR/ (skips what is done). Bodies are followed over the last 1200 (rules of 20261225-flow-food/beat.py)"""
import importlib.util, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "20261225-flow-food"))
q = importlib.util.spec_from_file_location("ffgo", H.parent / "20261225-flow-food" / "go.py"); g = importlib.util.module_from_spec(q); sys.modules["ffgo"] = g; q.loader.exec_module(g); sys.modules["go"] = g
from slowkeep import grow
def one(a):
    k, c, d = a; t0 = time.time(); P = {**g.LAW, **c}; P["eta"] = float(P["eta"])
    with np.errstate(all="ignore"): K = {"from": P["T"] - 1200}; O = grow(P, P["seed"], P["T"], n=48, h=.6, ti=P["ti"], n0=48, keep=K); np.savez_compressed(H / d / f"{k}.npz", last=O[-1][0], first=O[(P["T"] - 1200) // 4][0], **{q: (K[q] / K["n"]).astype("f4") for q in ("u", "th", "X", "Y", "A", "B")})
    r = dict(case=k, params={**P, "eta": str(P["eta"])}, ok=bool(np.isfinite(O[-1][1]).all()), followed_from=P["T"] - 1200, Xmean=[float(f"{o[1].mean():.4g}") for o in O[25:]], box=[[float(np.maximum(o[0] / 100. - 1.5, 0).sum()), int((o[0] > 100).sum())] for o in O[25:]], rings=[], tracks=g.beat.track(O, t0=P["T"] - 1200), seconds=round(time.time() - t0)); (H / d / f"{k}.json").write_text(json.dumps(r)); return r
if __name__ == "__main__":
    C = json.loads((H / sys.argv[1]).read_text())["cases"]; d = sys.argv[2]; (H / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for r in ex.map(one, [(k, c, d) for k, c in C.items() if not (H / d / f"{k}.json").exists()][:int(sys.argv[4]) if len(sys.argv) > 4 else None]): print(r["case"], r["seconds"], "s", "ok" if r["ok"] else "BROKEN", flush=True)
