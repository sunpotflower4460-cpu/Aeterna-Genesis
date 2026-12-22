"""nohold2.py DIR : exploration. Under law=oil the water around the donuts is too thin and dissolves them, so losing the torus there says little.
Here the water is first set to oil's own balance value (-1), so stuff is not dissolved; short steps of time are looked at."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import donut, sparse
D = sys.argv[1]


def one(name):
    u = np.load(f"{D}/{name}.npy"); u = np.maximum(u, -1); F, _ = sparse.grow(f"{D}/{name}-nohold2", 3, 48, .6, .02, 40, 1, u, law="oil"); out = []
    for i in (0, 1, 2, 5, 10, 20, 40): out.append((i, [(r["cells"], r["handles"]) for r in donut.shape.report(F[i] > 100, 20)]))
    return name, out


if __name__ == "__main__":
    for n in ("m90-224503", "m92-224504"): F = np.fromfile(f"{D}/{n}-no-hold.core", "u1").reshape(-1, 48, 48, 48); print("registered no-hold", n, [(i * 20, [(r["cells"], r["handles"]) for r in donut.shape.report(F[i] > 100, 20)]) for i in (0, 1, 5)])
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, ["m90-224503", "m90-224504", "m92-224502", "m92-224504"]))
    for n, o in R: print(n, *o, sep="\n   ")
    json.dump(dict(R), open(sparse.HERE / "nohold2.json", "w"))
