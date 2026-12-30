"""check.py : keeping the mean fields changes nothing: same soap and X as slow.py, bit for bit"""
import sys, numpy as np
import go as _g
from pathlib import Path
import importlib.util
import slowkeep as why
q = importlib.util.spec_from_file_location("slow", Path(__file__).resolve().parent.parent / "20270107-slow-soap" / "slow.py"); s = importlib.util.module_from_spec(q); q.loader.exec_module(s)
P = {**_g.LAW, "B": 1.9, "eta": np.inf, "DF": .1, "r": 1., "chi": -.3, "b": -.2, "M": .02}; K = {"from": 40}
a = s.grow(P, 3, 80, n=24, ti=.3); b = why.grow(P, 3, 80, n=24, ti=.3, keep=K); print("same", all((x[0] == y[0]).all() and (x[1] == y[1]).all() for x, y in zip(a, b)), "records", len(a), len(b), "kept", K["n"], "means u %.4f X %.4f A %.4f B %.4f" % tuple((K[k] / K["n"]).mean() for k in "uXAB"))
