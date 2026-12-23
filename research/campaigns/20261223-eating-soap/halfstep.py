"""halfstep.py DIR : not registered, decided after the result. Two seeds with many donuts, from the same white at half the time step."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
import os
import numpy as np
import run, eat  # run first: eat puts another folder with a run.py in front
def one(a):
    w, s = a; o = f"{sys.argv[1]}/half-{w}-{s}"; F = np.fromfile(o + ".core", "u1").reshape(-1, 48, 48, 48) if os.path.exists(o + ".npy") else eat.grow(o, w, -.9, .01, .03, 1000, 5, s, dt=.025)[0]; r = run.read(F, 1000, 5); return dict(white=w, seed=s, frames=len(F), born=r["n_first"], kept=r["n_kept"], until=[d["until"] for d in r["donuts"]], donuts=[[d["c_first"], d["c_end"]] for d in r["donuts"]])
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, [(w, s) for s in (224609, 224610) for w in ("still", "fed")]))
    json.dump(R, open("halfstep.json", "w"), indent=1); print(R)
