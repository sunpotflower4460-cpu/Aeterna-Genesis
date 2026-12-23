"""run.py DIR jobs : runs PLAN.json untouched, one json per run in evidence/. Finished runs are skipped, broken-off ones go on."""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import ring
H = Path(__file__).resolve().parent; S = ring.tori.shape


def read(F, P, ev, born=400, look=100):
    """plain donuts at t=born; each followed by largest overlap from frame to frame; twist, agreement, plainness and strength every `look`"""
    out = []; one = lambda q: q["handles"] == 1 and not ring.tori.wraps(q["mask"])
    for q in S.report(F[born // ev] > 100, 20):
        if not (one(q) and ring.donut.ends(q["mask"]) == 1): continue
        m = q["mask"]; log = []
        for i in range(born // ev, len(F)):
            if i > born // ev: lab = S.pieces(F[i] > 100); c = np.bincount(lab[m]); c[0] = 0; m = lab == c.argmax() if c.max() > 0 else None
            if m is None: break
            if i * ev % look == 0:
                k = [x for x in S.report(m, 20)]; ok = len(k) == 1 and one(k[0]); t = ring.twist(m, P[i]) if ok else (None, 0.); log.append(dict(t=i * ev, cells=int(m.sum()), plain=bool(ok and ring.donut.ends(m) == 1), twist=None if t[0] is None else abs(t[0]), agree=t[1], strength=round(float(abs(P[i][m]).mean()), 3)))
        a, b = log[0], log[-1]; clear = lambda x: x["agree"] >= .95 and x["strength"] >= .3; end = b["t"] == (len(F) - 1) * ev and b["plain"]
        out.append(dict(twist_born=a["twist"] if clear(a) else None, form_kept=end, twist_kept=bool(end and clear(b) and clear(a) and b["twist"] == a["twist"]), log=log))
    return out


def one(a):
    k, c, D = a; t0 = time.time(); F, P = ring.grow(f"{D}/{k}", c["mean"], c["r"], c["D"], c["heat"], c["T"], 20, c["seed"], c["uc"]); r = dict(case=k, params=c, frames=len(F), donuts=read(F, P, 20), strength=[round(float(abs(p[f > 100]).mean()), 3) if (f > 100).any() else None for f, p in zip(F, P)], seconds=round(time.time() - t0)); (H / "evidence" / f"{k}.json").write_text(json.dumps(r)); return r


if __name__ == "__main__":
    D = sys.argv[1]; os.makedirs(D, exist_ok=True); (H / "evidence").mkdir(exist_ok=True); C = json.loads((H / "PLAN.json").read_text())["cases"]
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:
        for r in ex.map(one, [(k, c, D) for k, c in C.items() if not (H / "evidence" / f"{k}.json").exists()]): print(r["case"], r["seconds"], [(d["twist_born"], d["form_kept"], d["twist_kept"]) for d in r["donuts"]], flush=True)
