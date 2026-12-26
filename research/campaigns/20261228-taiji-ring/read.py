"""read.py [DIR] : the lines of PLAN.json -> result.json"""
import json, sys
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; W = sys.argv[1] if len(sys.argv) > 1 else "evidence"; G = {g: {} for g in ("calm", "long", "storm", "wild")}; L = {}
for f in sorted((H / W).glob("*.json")): g = f.stem.split("-")[0]; G[g][f.stem] = json.loads(f.read_text()) if g in G else None
BIG = 80; med = lambda x: round(float(np.median(x)), 2) if len(x) else None
def share(g, w):   # per ring: mean over the frames in which it is at least BIG long; rings with >= 10 such frames
    return [float(np.mean([k for k, l in zip(r[w], r["L"]) if l >= BIG])) for o in G[g].values() for r in o["rings"] if sum(l >= BIG for l in r["L"]) >= 10]
rings = lambda g: [r for o in G[g].values() for r in o["rings"]]; ev = 1.; S = {g: (share(g, "ok"), share(g, "ch")) for g in G}
def many(ok, v): return [bool(sum(v) >= len(v) - 1), f"{sum(v)}/{len(v)} boxes"] if len(v) else [None, "no box"]
x, y = S["calm"]; L["R1 calm: taiji at every cut"] = [None if len(x) < 8 else bool(np.median(x) >= .8 and np.median(y) <= .1), dict(rings=len(x), taiji=med(x), chance=med(y))]
z = [r["L"][-1] / r["L"][0] for r in rings("calm") if len(r["L"]) >= 20]; L["R2 calm: they shrink"] = [None if len(z) < 8 else bool(np.mean([q < 1 for q in z]) >= .9), f"{sum(q < 1 for q in z)}/{len(z)}"]
keep = {g: [(k, r["t0"], len(r["L"]), r["L"][0], r["L"][-1], med(r["round"]), r["end"]) for k, o in G[g].items() for r in o["rings"] if len(r["L"]) >= 100 and r["L"][-1] >= .8 * r["L"][0]] for g in G}
L["R3 no ring keeps itself"] = [sum(q[5] >= .5 for g in keep for q in keep[g]) <= 1, {g: len(q) for g, q in keep.items()}, keep]
for g in ("storm", "wild"):
    A = [np.mean([t[2] > 0 for t in o["total"] if t[1] is not None and t[0] > o["params"]["T"] / 2]) >= .9 for o in G[g].values()]; B = [any(r["how"] != "first look" and max(r["L"]) >= 1.5 * r["L"][0] and max(r["L"]) >= BIG for r in o["rings"]) for o in G[g].values()]; L[f"R4 {g}: always some ring, and young ones that grow"] = [bool(len(A) and sum(A) >= len(A) - 1 and sum(B) >= len(B) - 1), f"there {sum(A)}, grow {sum(B)} of {len(A)}"]
late = {g: [sum(r["t0"] > o["params"]["T"] / 2 for r in o["rings"]) for o in G[g].values()] for g in G}; L["R5 births in the second half: calm few, storm and wild many"] = [bool(med(late["calm"]) is not None and med(late["calm"]) <= 1 and all(med(late[g]) and med(late[g]) >= 10 for g in ("storm", "wild"))), late]
for g in ("storm", "wild"): x, y = S[g]; L[f"R6 {g}: taiji less than calm, more than chance"] = [None if len(x) < 8 else bool(np.median(x) < np.median(S["calm"][0]) and np.median(x) >= 3 * max(np.median(y), .03)), dict(rings=len(x), taiji=med(x), chance=med(y))]
L["told: long"] = dict(rings=len(S["long"][0]), taiji=med(S["long"][0]), chance=med(S["long"][1])); L["told: longest life per box"] = {g: [max((len(r["L"]) for r in o["rings"]), default=0) for o in G[g].values()] for g in G}; L["told: roundness"] = {g: med([v for r in rings(g) for v in r["round"]]) for g in G}
L["told: length at the end"] = {g: [o["total"][-1][1] for o in G[g].values()] for g in G}; L["told: from nothing"] = {g: sum(r["how"] == "from nothing" for r in rings(g)) for g in G}; L["ends"] = {g: {e: sum(r["end"] == e for r in rings(g)) for e in sorted({r["end"] for r in rings(g)})} for g in G}
for k, v in L.items(): print(k, json.dumps(v)[:700])
if W == "evidence": (H / "result.json").write_text(json.dumps(L, indent=1))
