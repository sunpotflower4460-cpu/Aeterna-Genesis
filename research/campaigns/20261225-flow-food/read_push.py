"""read_push.py : the eight whites of PLAN_push.json (and the two old ones for sight) -> result_push.json"""
import json
import numpy as np
from pathlib import Path
from scipy.signal import find_peaks
H = Path(__file__).resolve().parent; o = {}; J = lambda k: json.loads((H / "pilots" / f"{k}-225701.json").read_text())
for w in ("near", "nearp15", "nearp20", "slow", "midp15", "midp20"):
    F, N = J(w + "-flow"), J(w + "-none"); f, n = np.array(F["box"]), np.array(N["box"]); L = [np.array(x["log"]) for x in F["rings"] if x["log"]]; S = lambda j: sum(l[:, j].sum() for l in L); per = lambda b, j: b[:, j].sum() / b[:, 0].sum(); pk = lambda r: (100 + 4 * find_peaks(np.array(r["Xmean"]), prominence=.1)[0]).tolist(); kept = lambda r: [sum(x["fate"] == "kept" for x in r["rings"]), len(r["rings"])]
    q = o[w] = dict(ok=[F["ok"], N["ok"]], rings_flow_A=S(3) / S(2) if L else None, each_ring=[round(float(l[:, 3].sum() / l[:, 2].sum()), 4) for l in L], rings_flow_B=S(7) / S(6) if L else None, box_flow_A=f[:, 3].sum() / f[:, 2].sum(), box_flow_B=f[:, 7].sum() / f[:, 6].sum(), most_at_once=float((f[:, 3] / f[:, 2]).max()), more_A=per(f, 2) / per(n, 2) - 1, more_B=per(f, 6) / per(n, 6) - 1, beats_flow=pk(F), beats_none=pk(N), kept_flow=kept(F), kept_none=kept(N), fates_flow=[(x["fate"], x["t"]) for x in F["rings"]], fates_none=[(x["fate"], x["t"]) for x in N["rings"]], soap=[round(float(f[:, 0].min())), round(float(f[:, 0].max()))], speed=F["speed"], spread_back=[f[:, 4].sum() / f[:, 2].sum(), f[:, 5].sum() / f[:, 2].sum()])
    q["rule"] = [bool(L and q["rings_flow_A"] >= .05), bool(q["more_A"] >= .02), bool(len(q["beats_flow"]) >= 2 and q["kept_flow"][0] >= 2)]
if __name__ == "__main__":
    for k, v in o.items(): print("==", k); [print("   ", a, [round(z, 4) if isinstance(z, float) else z for z in b] if isinstance(b, list) else (round(float(b), 4) if b is not None else None)) for a, b in v.items()]
    (H / "result_push.json").write_text(json.dumps(o, indent=1, default=float))
