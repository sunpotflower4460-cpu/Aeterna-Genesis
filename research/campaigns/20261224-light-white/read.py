"""read.py : registered reading of PLAN.json -> result.json"""
import json
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; D = {}
for k in json.loads((H / "PLAN.json").read_text())["cases"]: a, s = k.rsplit("-", 1); D.setdefault(a, {})[int(s)] = json.loads((H / "evidence" / f"{k}.json").read_text())
o = {}; W = ("full", "patchy", "drying"); rings = lambda a, q: [[x for x in d["rings"] if x["kind"] == q] for d in D[a].values()]
o["filled at the end"] = {a: [round(d["filled"], 2) for d in D[a].values()] for a in D}
o["K1"] = dict(runs_without=sum(all(x["life"] < 40 for x in r) for a in W for r in rings(a, "bright")), born={a: sum(map(len, rings(a, "bright"))) for a in W}, longest={a: max([x["life"] for r in rings(a, "bright") for x in r], default=None) for a in W})
for a in W: l = [x["life"] for r in rings(a, "dark") for x in r]; o["K2 " + a] = dict(runs_with=sum(bool(r) for r in rings(a, "dark")), born=len(l), median_life=float(np.median(l)) if l else None, life40=sum(x >= 40 for x in l), life200=sum(x >= 200 for x in l), longest=max(l, default=None), ends={e: sum(x["end"] == e for r in rings(a, "dark") for x in r) for e in ("gone", "hole lost", "joined", "branched", "alive")}, with_line=sum(x["line"] > 0 for r in rings(a, "dark") for x in r))
B = [np.array(d["book"]) for d in D["full"].values()]; B = [b[(b[:, 0] >= 400)] for b in B]; o["K4"] = dict(in_over_out=[float(b[:, 4].mean() / b[:, 5].mean()) for b in B], renewal=[float(b[:, 1].mean() / b[:, 5].mean()) for b in B])
o["fine grid, full, t 60-240"] = {n: [dict(born=sum(x["kind"] == "dark" and x["t0"] <= 240 for x in D[n][s]["rings"]), longest=max([x["life"] for x in D[n][s]["rings"] if x["kind"] == "dark" and x["t0"] <= 240], default=None)) for s in (226101, 226102)] for n in ("full", "fine")}
for k, x in o.items(): print(k, x)
(H / "result.json").write_text(json.dumps(o, indent=1))
