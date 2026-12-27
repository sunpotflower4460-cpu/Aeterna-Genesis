"""long.py : after the fact. Every ring that lives >= 200 as one round ring (median roundness >= .5) and does not end smaller than .8 of its first length (rule R3 of 20261228-taiji-ring, with 200 for 100 told too); boxes that are the same start are counted once (the longest record)"""
import json
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; C = H.parent / "20261228-taiji-ring"; A = {}
for d in (C / "evidence", C / "edge", C / "stay", H / "screen", H / "confirm", H / "quiet"):
    for f in sorted(d.glob("*.json")):
        o = json.loads(f.read_text()); p = o["params"]
        if p["dt"] == .1 and (k := (p["n"], p["b"], p["c"], p["seed"])) not in A or p["dt"] == .1 and p["T"] > A[k]["params"]["T"]: A[k] = o
G = {}
for k, o in A.items():
    q = G.setdefault((k[1], k[2], k[0]), [0, 0, 0, []]); q[0] += 1; Z = [r for r in o["rings"] if r.get("round") and len(r["L"]) >= 100 and np.median(r["round"]) >= .5 and r["L"][-1] >= .8 * r["L"][0]]; q[1] += bool(Z); q[2] += any(len(r["L"]) >= 200 for r in Z); q[3] += [(k[3], int(r["t0"]), len(r["L"]), r["L"][0], r["L"][-1], round(float(np.median(r["round"])), 2), round(float(np.mean(r["ok"])), 2), r["end"]) for r in Z if len(r["L"]) >= 150]
for k, v in sorted(G.items()): print("b %s c %s box %d:" % k, "boxes", v[0], "with a ring >= 100", v[1], ">= 200", v[2], v[3])
