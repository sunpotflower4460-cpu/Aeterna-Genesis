"""doubt.py : after the fact, not registered"""
import json, sys
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "20261228-taiji-ring")]
from hold import hold
A = [(f, json.loads(f.read_text())) for d in ("../20261228-taiji-ring/evidence", "../20261228-taiji-ring/edge", "../20261228-taiji-ring/stay", "screen", "confirm") for f in sorted((H / d).resolve().glob("*.json"))]
print("1. every round ring that held >= 90 anywhere: box, from, held, length, taiji, roundness, a plain round ring would hold (R^2/2 falling by 1.42 as in calm), end; the length every 20")
n = 0
for f, o in A:
    for r in o["rings"]:
        if not r.get("round"): continue
        h = hold(r)
        if h[0] >= 90: n += 1; i = int(h[1] - r["t0"]); hi = max(r["L"][i:i + h[0]]); p = (hi * .75 / 2 / np.pi) ** 2 / 2 * (1 - .64) / 1.42; print("  ", f.parent.name, o["case"], h, "plain", round(p), r["end"], "| life", len(r["L"]), "|", r["L"][i::20])
print("   number", n)
print("2. all rings: held / plain, for holds >= 30: median, 95 %, most, by white")
G = {}
for f, o in A:
    for r in o["rings"]:
        if r.get("round") and (h := hold(r))[0] >= 30: i = int(h[1] - r["t0"]); hi = max(r["L"][i:i + h[0]]); G.setdefault(o["case"].rsplit("-", 1)[0], []).append(h[0] / ((hi * .75 / 2 / np.pi) ** 2 / 2 * .36 / 1.42))
for g, v in G.items(): print("  ", g, len(v), np.round([np.median(v), np.percentile(v, 95), max(v)], 2))
