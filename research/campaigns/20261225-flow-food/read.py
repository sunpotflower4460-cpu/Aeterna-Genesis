"""read.py : the pilots side by side -> result.json"""
import glob, json
import numpy as np
from pathlib import Path
from scipy.signal import find_peaks
H = Path(__file__).resolve().parent; o = {}
for f in sorted(glob.glob(str(H / "pilots" / "*.json"))):
    r = json.load(open(f)); b = np.array(r["box"]); X = np.array(r["Xmean"]); p = find_peaks(X, height=1.5 * np.median(X), distance=6)[0] * 4 + 100; L = [np.array(x["log"]) for x in r["rings"] if len(x["log"]) >= 10]; s = lambda j: b[:, j].sum()
    o[r["case"]] = dict(ok=r["ok"], fates={q: sum(x["fate"] == q for x in r["rings"]) for q in ("kept", "closed", "joined", "branched", "gone")}, X_range=[round(float(X.min()), 2), round(float(X.max()), 2)], beats=p.tolist(), box_A_per_soap=round(float(s(2) / s(0)), 4), box_B_per_soap=round(float(s(6) / s(0)), 4), box_flow_A=round(float(s(3) / s(2)), 4), box_flow_B=round(float(s(7) / s(6)), 4), box_spread_A=round(float(s(4) / s(2)), 3), box_back_A=round(float(s(5) / s(2)), 3), soap=round(float(b[:, 0].mean())), rings_flow_A=[round(float(l[:, 3].sum() / l[:, 2].sum()), 4) for l in L], rings_flow_B=[round(float(l[:, 7].sum() / l[:, 6].sum()), 4) for l in L], rings_A_per_soap=round(float(sum(l[:, 2].sum() for l in L) / max(sum(l[:, 0].sum() for l in L), 1e-9)), 4), own_soap_left=[(x["t"], x["fate"], x["dye"][-1]) for x in r["rings"] if x.get("dye")])
for w in sorted({k.split("-")[0] for k in o}):
    for k in o:
        if k.startswith(w + "-flow"):
            n = k.replace("flow", "none")
            if n in o: o[k]["more A in all than without flow, box"] = round(o[k]["box_A_per_soap"] / o[n]["box_A_per_soap"] - 1, 4); o[k]["more B in all"] = round(o[k]["box_B_per_soap"] / o[n]["box_B_per_soap"] - 1, 4)
for k, v in o.items(): print("==", k); [print("   ", a, b) for a, b in v.items()]
(H / "result.json").write_text(json.dumps(o, indent=1, default=int))
