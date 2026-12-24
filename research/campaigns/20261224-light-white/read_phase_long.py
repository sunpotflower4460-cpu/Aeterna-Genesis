"""read_phase_long.py : registered reading of PLAN_phase_long.json (written before any long run was read) -> result_phase_long.json. M4 is in ring_picture_data.py (one box)."""
import json
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks
H = Path(__file__).resolve().parent; o = {}; S = range(226301, 226309); A = {s: json.loads((H / "evidence_phase" / f"p-g3.5-d0.3-{s}.json").read_text()) for s in S}; B = {s: json.loads((H / "evidence_phase_long" / f"long-{s}.json").read_text()) for s in S}
key = lambda x: (x["kind"], x["t0"], x["size"][0]); o["check"] = dict(records=all(A[s]["rec"] == B[s]["rec"][:len(A[s]["rec"])] for s in S), rings=all({key(x) for x in A[s]["rings"]} == {key(x) for x in B[s]["rings"] if x["t0"] <= 400} for s in S))
K = [(s, next(y for y in B[s]["rings"] if key(y) == key(x))) for s in S for x in A[s]["rings"] if x["end"] == "alive" and x["life"] >= 200]; o["M1"] = [dict(seed=s, t0=x["t0"], life=x["life"], end=x["end"], ended_at=x["t0"] + x["life"]) for s, x in K]
L = [(s, x) for s in S for x in B[s]["rings"] if x["life"] >= 200]; o["M2"] = dict(born_after_400=sum(x["t0"] > 400 for _, x in L), all=len(L), kinds={k: sum(x["kind"] == k for _, x in L) for k in ("line", "light")})
def lag(v):
    v = np.array(v, float); t = np.arange(len(v)); v = v - np.polyval(np.polyfit(t, v, 1), t); a = np.correlate(v, v, "full")[len(v) - 1:]; a = a / a[0] * len(v) / (len(v) - t); hi = min(37, len(v) * 2 // 3); p = [i for i in find_peaks(a[:hi + 1])[0] if i >= 5]
    return (0, 0.) if not p else (4 * int(max(p, key=lambda i: a[i])), float(max(a[i] for i in p)))
o["M3"] = []
for s, x in L: v = x["size"]; h = len(v) // 2; q, q1, q2 = lag(v), lag(v[:h]), lag(v[h:]); o["M3"].append(dict(seed=s, t0=x["t0"], life=x["life"], end=x["end"], size=[v[0], max(v), v[-1]], lag=q, halves=[q1, q2], breathes=bool(q[1] >= .5 and q1[0] > 0 and q2[0] > 0 and abs(q1[0] - q2[0]) <= .25 * max(q1[0], q2[0]))))
o["line density, K, reach every 200"] = {s: [B[s]["rec"][i][2:] for i in range(50, len(B[s]["rec"]), 50)] for s in S}
for k, v in o.items(): print(k, *(v if isinstance(v, list) else [v]), sep="\n  ")
(H / "result_phase_long.json").write_text(json.dumps(o, indent=1))
