"""go.py FILE GROUP JOBS : whites of split.py, untouched after t=0. Kept: rings of t=100 and their fate, every ring / ball of t=T0 followed (beat.track: X inside, soap cells), the matter of the box every 4."""
import json, sys, time, importlib.util
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from split import H, U0, grow, run, th
sys.path.append(str(H.parent / "20261225-flow-food"))
import beat
from holes import follow
q = importlib.util.spec_from_file_location("go_old", H.parent / "20261225-flow-food" / "go.py"); old = importlib.util.module_from_spec(q); sys.modules["go"] = old; q.loader.exec_module(old); fate = old.fate
LAW = {**run.LAW, "un": .2, "hseed": 1, "ti": .3, "b": -.2, "chi": -.3, "DF": .1, "r": 1., "eta": "inf", "out": True, "B": 2.5, "kp": .05, "kd": .005, "slim": True}
def one(a):
    k, c, d = a; t0 = time.time(); P = {**LAW, **c}; n = int(P.get("n", 48)); h = 28.8 / n; T = P.get("T", 400); C = []; dp = 4 * .05
    def watch(now, u, vf, dp): C.append((now, (u.mean() - U0) / 2, u.min(), (np.maximum(u - U0, 0) * (u > 0)).mean() / 2))
    with np.errstate(all="ignore"): O = grow({**P, "eta": float(P["eta"])}, P["seed"], T, n=n, h=h, ti=P["ti"], watch=watch, budget=True, n0=48, dt=P.get("dt", .05), react=P.get("react", True))
    C = np.array(C); at = np.arange(len(O)) * 4.; box = dict(soap=np.interp(at, C[:, 0], C[:, 1]), inside=np.interp(at, C[:, 0], C[:, 3]), A=[o[3].mean() for o in O], B=[o[4].mean() for o in O], X=[o[1].mean() for o in O], useA=[o[7][0, 0] for o in O], useA_in=[o[7][1, 0] for o in O], backA=[o[7][0, 3] for o in O], flowA_in=[o[7][1, 1] for o in O], spreadA_in=[o[7][1, 2] for o in O], useB_in=[o[7][1, 4] for o in O], cells=[int((o[0] > 100).sum()) for o in O], Ain=[o[3][o[0] > 100].mean() if (o[0] > 100).any() else 0. for o in O], Xin=[o[1][o[0] > 100].mean() if (o[0] > 100).any() else 0. for o in O], pieces=[[(int(m.sum()), int(q), bool(w)) for m, q, w in fate.pieces(O[i][0])] for i in range(0, len(O), 25)])
    box = {q: v if q in ("pieces", "cells") else [float(f"{x:.5g}") for x in v] for q, v in box.items()}; T0 = P.get("T0", 100); R = fate.fates(O); R = [{q: v for q, v in x.items() if q in ("fate", "t", "n0", "at", "M")} for x in R]
    r = dict(case=k, params=P, ok=bool(np.isfinite(O[-1][1]).all()), least_u=float(C[C[:, 0] > 5, 2].min()), box=box, rings=R, tracks=beat.track(O, t0=T0), follow=follow(O, fate, t0=T0), seconds=round(time.time() - t0)); (H / d / f"{k}.json").write_text(json.dumps(r, default=lambda v: v.item())); return r
def say(r):
    b = r["box"]; f = lambda q: [round(float(x), 3) for x in b[q][::25]]; print(r["case"], f'{r["seconds"]}s', "ok" if r["ok"] else "BROKEN", "least u %.2f" % r["least_u"], "| soap", f("soap"), "| A", f("A"), "\n    pieces", [(len(p), sum(k == 1 and not w for _, k, w in p), sum(k > 1 or w for _, k, w in p)) for p in b["pieces"]], "(all, one hole, net) | rings of 100:", [(x["fate"], x["t"]) for x in r["rings"]], "| followed:", [(x["kind"], x["end"], x["t"], round(x["cells"]), x["soap"][-1] if x["soap"] else 0, x["beat"]["n"], x["beat"]["height"][-1:]) for x in r["tracks"]], flush=True)
def go(C, d, jobs):
    with ProcessPoolExecutor(jobs) as ex:
        for r in ex.map(one, [(k, c, d) for k, c in C.items() if not (H / d / f"{k}.json").exists()], chunksize=1): say(r)
if __name__ == "__main__": P = json.loads((H / sys.argv[1]).read_text()); go(P[sys.argv[2]], P["dir"], int(sys.argv[3]))
