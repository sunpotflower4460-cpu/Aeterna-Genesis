"""confirm.py : registered reading of PLAN2.json -> result2.json"""
import contextlib, io, json
from pathlib import Path
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import readout as ro
import waiting
H = Path(__file__).resolve().parent; C = json.loads((H / "PLAN2.json").read_text())["cases"]; R = {k: json.loads((H / "evidence2" / f"{k}.json").read_text()) for k in C if (H / "evidence2" / f"{k}.json").exists()}; print("runs", len(R), "of", len(C)); ro.C, ro.R = C, R; o = {}
for p in ("b0.7", "b1.0", "fine"):
    q = list(ro.rows(p))
    if q: o[p] = dict(twisted=ro.tally([x for x in q if x["tw"]]), untwisted=ro.tally([x for x in q if not x["tw"]]), hole_same_ring=ro.paired(q, ro.alive), radius140_same_ring=ro.paired(q, lambda x: x["R0"]), waiting_for_reference=waiting.paired(q, 400)); print(p); [print("  ", k, v) for k, v in o[p].items()]
E = []
for k, r in R.items():
    if not k.startswith("order"): continue
    for L in r["rings"]:
        g = {x[0]: x for x in L["log"]}; a = g.get(140)
        if not (a and a[7] and a[3] >= .95 and a[2] > 0 and L["end"] == "hole closed"): continue
        z = [x for x in L["log"] if x[0] >= 140]; tw = [x[0] for x in z if x[3] >= .95 and x[2] != 0]; slip = next((x[0] for x in z if x[0] > max(tw)), L["t_end"]); w = lambda lo, hi: [(x[0], x[5] - x[6]) for x in z if lo <= x[0] <= hi]; sl = lambda v: round(float(np.polyfit(*zip(*v), 1)[0]), 5) if len(v) > 2 else None
        E.append(dict(case=k, slip=slip, close=L["t_end"], lead=L["t_end"] - slip, before=sl(w(slip - 20, slip)), after=sl(w(slip, L["t_end"])), hole_at_140=round(a[5] - a[6], 3), hole_at_slip=round(next((x[5] - x[6] for x in z if x[0] >= slip), np.nan), 3)))
if E: b = [e for e in E if e["before"] is not None and e["after"] is not None]; o["order"] = dict(rings=E, n=len(E), turn_gone_4_before=sum(e["lead"] >= 4 for e in E), judged=len(b), faster_after=sum(e["after"] < e["before"] for e in b), narrowing_before=sum(e["before"] < 0 for e in b)); [print(e) for e in E]; print({k: v for k, v in o["order"].items() if k != "rings"})
json.dump(o, open(H / "result2.json", "w"), indent=1)
