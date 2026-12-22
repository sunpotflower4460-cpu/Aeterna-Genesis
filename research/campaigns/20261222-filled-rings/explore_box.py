"""EXPLORATION, written after reading wind-s223303: is a division caused by the ring meeting itself across the glued faces?
The registered starts are recomputed, plus a box 96 wide (3.4 times the volume). A piece that wraps the box gets handles = -9.
free_division: the divided piece did not wrap in its last 3 frames. free_turn: born by division, torus, divides, and neither it
nor its parent ever wrapped.   python explore_box.py EXE OUT.json"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import fields, tree, wrap


def one(j):
    exe, name, N, amount, seed = j
    with tempfile.TemporaryDirectory() as d:
        np.stack(fields.drop(N, amount, seed=seed)).astype(complex).tofile(d + "/i")
        subprocess.run([exe, d + "/i", d + "/o", *map(str, (N, N, N, .1, .2, .7, 1e9, 20, 400, 4, 1, fields.G, 4, 1))], check=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
        F = tree.frames(np.memmap(d + "/o.rho", "f4", "r").reshape(-1, 2, N, N, N)[:, 1])
        wide = []
        for f in F:
            row = []
            for x in f:
                w, u = wrap.unfold(x["mask"])
                if any(w):
                    x["handles"], x["cavities"] = -9, 0
                row.append((round(x["vol"]), x["handles"], [int(a) + 1 for a in np.ptp(u, 0)]))
            wide.append(row)
        T = tree.tree(F)
    if name == "wide":
        name = "wide96"
    free = lambda v: -9 not in v["handles"]
    div = [v for v in T if v["fate"] == "divide"]
    turn = [v for v in div if v["full_turn"] and free(v) and free(T[v["parent"]])]
    tori = [i for i, r in enumerate(wide) if any(h == 1 and v >= .25 * amount for v, h, _ in r)]
    return dict(case=f"{name}-a{amount}-s{seed}", N=N, first_free_torus=4 * tori[0] if tori else None, free_torus_frames=len(tori), first_wrap=next((4 * i for i, r in enumerate(wide) if any(h == -9 for _, h, _ in r)), None),
                divisions=len(div), free_divisions=sum(-9 not in v["handles"][-3:] for v in div), first_division=min((4 * v["end"] for v in div), default=None),
                torus_that_divided_free=[dict(t=4 * v["end"], gen=v["gen"]) for v in div if free(v) and v["torus"]], free_turns=len(turn), pieces=wide, tree=T)


if __name__ == "__main__":
    S = [223303, 223307, 223309, 223313, 223317, 223319, 223321, 223327]
    J = [(sys.argv[1], "wide", 96, a, s) for a in (800, 3000) for s in S[:2]] + [(sys.argv[1], "wind", 64, 3000, s) for s in S] + [(sys.argv[1], "small", 64, 800, s) for s in S[:4]]
    R = []
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one, J):
            R.append(r)
            print({k: v for k, v in r.items() if k not in ("pieces", "tree")}, flush=True)
            json.dump(R, open(sys.argv[2], "w"))
