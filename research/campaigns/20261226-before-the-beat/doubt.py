"""doubt.py : looks after the result, not registered -> analysis/doubt.txt"""
import json, sys
import numpy as np
from collections import Counter
from holes import life
from phase import H, peaks
R = {f.stem: json.loads(f.read_text()) for f in sorted((H / "evidence").glob("*.json"))}; G = ("full", "steady", "weak"); S = range(226101, 226107)
print("1. other limits for 'lost' (hole shut >= stay): median loss time of a box minus full | rings lost / rings")
for stay in (40, 100, 140, 200, 300):
    m = {g: [np.median([life(x, 1400, stay=stay)[0] for x in R[f"{g}-{s}"]["follow"]]) for s in S] for g in G}; n = {g: (sum(life(x, 1400, stay=stay)[0] < 1400 for s in S for x in R[f"{g}-{s}"]["follow"]), sum(len(R[f"{g}-{s}"]["follow"]) for s in S)) for g in G}; print("  stay", stay, {g: [float(a - b) for a, b in zip(m[g], m["full"])] for g in G[1:]}, n)
print("2. how the rings end (joined / shut for good / shut at the end / kept)"); [print("  ", g, dict(Counter(life(x, 1400)[1] for s in S for x in R[f"{g}-{s}"]["follow"]))) for g in G]
print("3. shuts by length; start from the nearest peak; cells at the start of the shut")
for g in G:
    a, b, ca, cb = [], [], [], []
    for s in S:
        r = R[f"{g}-{s}"]; k, _ = peaks(r)
        for x in r["follow"]:
            for t, n in life(x, 1400)[2]:
                i = (t - 200) // 4; o = int(t - k[abs(k - t).argmin()]); c = x["soap"][min(i, len(x["soap"]) - 1)]; end = t + n >= 1400
                if n < 200 and not end: a.append((n, o)); ca.append(c)
                elif n >= 200: b.append((n, o)); cb.append(c)
    q = lambda v: "none" if not v else f"{min(v)}..{max(v)} median {np.median(v):.0f}"
    print("  ", g, "| open again:", len(a), "length", q([x for x, _ in a]), "from peak", q([y for _, y in a]), "cells", q(ca), "| for good:", len(b), "from peak", q([y for _, y in b]), "cells", q(cb))
print("4. mean cells of the rings of t=200 followed, every 200 from 200 (rings still followed)")
for g in G: print("  ", g, [int(np.mean([x["soap"][i] for s in S for x in R[f"{g}-{s}"]["follow"] if len(x["soap"]) > i])) for i in range(0, 300, 50)])
print("5. time step halved, box 226101, to 800"); [print("  ", g, "dt .05", [life(x, 800) if False else [y for y in life(x, 1400)[2] if y[0] < 800] for x in R[f"{g}-226101"]["follow"]], "| dt .025", [life(x, 800)[2] for x in R[f"half_{g}-226101"]["follow"]]) for g in ("full", "steady")]
print("6. biggest piece without a hole at t=200, and rings lost")
for g in G: print("  ", g, [(max([m for m, k, w in R[f"{g}-{s}"]["box"]["pieces"][2] if k == 0], default=0), sum(life(x, 1400)[0] < 1400 for x in R[f"{g}-{s}"]["follow"]), len(R[f"{g}-{s}"]["follow"])) for s in S])
