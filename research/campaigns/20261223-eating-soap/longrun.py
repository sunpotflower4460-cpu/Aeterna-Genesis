"""longrun.py SPDIR OUT jobs : the registered sparse-soap boxes (mean -.92), carried on from t=2000 to 10000. Nothing is touched: the saved field at t=2000 goes on under the same law."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "20261222-sparse-soap"))
import donut, sparse


def one(name):
    u = np.load(f"{sys.argv[1]}/{name}-longer.npy"); F, E = sparse.grow(f"{sys.argv[2]}/{name}-10000", 3, 48, .6, .05, 8000, 100, u); q = donut.tori.follow(F, 100)
    r = dict(run=name, t0=2000, every=100, tori=q["tori"], tracks=[dict(t0=2000 + t["t0"], t1=2000 + t["t1"], cells=t["cells"]) for t in q["tracks"]], energy=[e[1] for e in E], looks={2000 + 1000 * i: [{k: int(v) for k, v in d.items()} for d in donut.donuts(F[10 * i])] for i in range(9)})
    (HERE / f"long-{name}.json").write_text(json.dumps(r)); return r


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for r in ex.map(one, [f"m92-22450{i}" for i in (1, 2, 3, 4)]): print(r["run"], [(t["t0"], t["t1"], t["cells"][::20] + t["cells"][-1:]) for t in r["tracks"]], flush=True)
