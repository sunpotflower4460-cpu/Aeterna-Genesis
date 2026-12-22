"""readfollow.py DIR: tori in the follow-up runs -> followup.json"""
import json, sys, glob, os
import importlib.util
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import tori
_s = importlib.util.spec_from_file_location('mw_run', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'run.py')); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); lives = _m.lives
shape = tori.shape


def one(f):
    w = os.path.basename(f)[:-5]; n = 72 if w.startswith("fine") else 48; F = np.fromfile(f, "u1").reshape(-1, n, n, n); ev = 20 if w.startswith("long") else 10
    q = tori.follow(F, ev); T = (len(F) - 1) * ev; e = np.genfromtxt(f[:-5] + ".csv", delimiter=",", names=True)["energy"]
    last = [dict(cells=r["cells"], holes=r["handles"], cavities=r["cavities"], spans=bool(tori.wraps(r["mask"]))) for r in shape.report(F[-1] > 100, 20)]
    return w, dict(T=T, tori=q["tori"], tracks=[dict(t0=t["t0"], t1=t["t1"], cells=t["cells"]) for t in q["tracks"][:10]], lives_on=len(lives(q, T, ev)), last=last, energy=[float("%.6g" % e[i]) for i in (0, len(e) // 2, -1)])


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: R = dict(ex.map(one, sorted(glob.glob(sys.argv[1] + "/*.core"))))
    json.dump(R, open("followup.json", "w"))
    for w, r in R.items(): print(w, "T", r["T"], "tori", r["tori"][0], r["tori"][len(r["tori"]) // 2], r["tori"][-1], "lives", r["lives_on"], [(t["t0"], t["t1"], t["cells"][0], t["cells"][-1]) for t in r["tracks"][:3]], "holes", [x["holes"] for x in r["last"]], r["energy"])
