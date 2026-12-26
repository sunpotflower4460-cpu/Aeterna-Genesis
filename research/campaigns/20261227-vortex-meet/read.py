"""read.py [DIR] : the lines of PLAN.json -> result.json"""
import json, sys
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; d = sys.argv[1] if len(sys.argv) > 1 else "evidence"
D = {f.stem: json.loads(f.read_text()) for f in sorted((H / d).glob("*.json"))}; D = {k: r for k, r in D.items() if "meetings" in r}; L = {}
for g in ("calm", "fed"):
    B = {k: r for k, r in D.items() if k.startswith(g) or (g == "fed" and k.startswith("wind"))}
    M = {k: [e for e in r["meetings"] if e["later"] is not None] for k, r in B.items()}; z = {k: (sum(e["later"] == [] for e in v), len(v)) for k, v in M.items()}; a, n = map(sum, zip(*z.values())); few = sum(q[0] <= .1 * q[1] for q in z.values())
    L[f"V1 {g}"] = [bool(n >= 30 and a <= .1 * n and few >= len(z) - 2), f"{a}/{n} left nothing", z]
    R = [x for r in B.values() for x in r["rings"] if x["t1"] - x["t0"] >= 20]; up = sum(x["L"][-1] > x["L"][0] for x in R); s = (len(R) - up if g == "calm" else up); L[f"V3 {g}"] = [bool(len(R) >= 15 and s >= (.8 if g == "calm" else .6) * len(R)), f"{up}/{len(R)} longer at the end than at the start"]
    still = sum(abs(x["L"][-1] / x["L"][-5] - 1) < .1 for x in R if len(x["L"]) >= 5); L[f"V4 {g}"] = [bool(len(R) >= 15 and still <= .3 * len(R)), f"{still}/{len(R)} changed less than 10 % in their last 20"]
    N = [e for v in M.values() for e in v if e["later"] == []]; L[f"V6 {g}"] = [None if len(N) < 8 else bool(sum(sum(e["L"]) <= 80 for e in N) >= .8 * len(N)), len(N), [(e["L"], e["beside"]) for e in N]]
    L[f"told {g}"] = dict(ends={q: sum(x["end"] == q for r in B.values() for x in r["rings"]) for q in ("met", "pinched in two", "shrank away", "became a line", "still there")}, born={q: sum(x["how"] == q for r in B.values() for x in r["rings"]) for q in ("start", "cut from a line", "cut from a ring", "rings met", "grew over the limit", "none before")}, longest_untouched=max((x["t1"] - x["t0"] for x in R), default=0), length_end={k: r["length_all"][-1] for k, r in B.items()}, sparse_from={k: r["sparse_from"] for k, r in B.items()}, sizes_small_meetings=[sum(sum(e["L"]) <= 80 for v in M.values() for e in v), n])
L["V2"] = [all(r["lines_gone_alone"] == 0 for r in D.values()), {k: r["lines_gone_alone"] for k, r in D.items()}]; L["V5"] = [all(r["any_size_from_nothing"] <= 1 for r in D.values()), {k: r["any_size_from_nothing"] for k, r in D.items()}]
for k, x in L.items(): print(k, json.dumps(x, default=str)[:900])
if d == "evidence": (H / "result.json").write_text(json.dumps(L, indent=1, default=str))
