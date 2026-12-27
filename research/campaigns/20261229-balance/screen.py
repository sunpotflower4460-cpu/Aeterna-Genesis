"""screen.py DIR : for every white: rings coming down (down.py), the longest HOLD (hold.py), and rings with a line through the hole"""
import json, sys
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "20261228-taiji-ring")]
from hold import hold
from down import looks
from rate import windows
BIN = ((24, 38), (38, 60), (60, 95), (95, 200)); G = {}
for f in sorted((H / sys.argv[1]).glob("*.json")): G.setdefault(f.stem.rsplit("-", 1)[0], []).append(json.loads(f.read_text()))
for g, O in G.items():
    X = [x for o in O for x in looks(o) if x[0] == "down"]; D = [(len(v), round(float(np.mean(v)), 2)) if len(v := [x[2] for x in X if a <= x[1] < b]) >= 10 else (len(v), None) for a, b in BIN]; hs = [max((hold(r)[0] for r in o["rings"]), default=0) for o in O]; cand = any(m is not None and m >= -.3 for _, m in D) or max(hs) >= 100
    th = {}
    for o in O:
        for r in o["rings"]:
            q = [abs(v) for v in r["thread"] if v is not None]
            if len(q) >= 5: m = int(np.median(q)); th.setdefault("0" if m == 0 else "1+", []).append((len(r["L"]), hold(r)[0]))
    print(g, "CANDIDATE" if cand else "-", "| coming down, by size (looks, rate)", D, "| hold", hs, "| length of lines, end", [o["total"][-1][1] for o in O], "| rings with 0 / 1+ threads: number, median life, longest hold", {k: (len(v), float(np.median([x[0] for x in v])), max(x[1] for x in v)) for k, v in th.items()})
