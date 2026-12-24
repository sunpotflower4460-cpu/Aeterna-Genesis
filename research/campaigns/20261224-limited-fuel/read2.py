"""read2.py : registered reading of PLAN2.json -> result2.json"""
from read import *
D2 = {}
for k in json.loads((H / "PLAN2.json").read_text())["cases"]: a, s = k.rsplit("-", 1); D2.setdefault(a, {})[int(s)] = json.loads((H / "evidence2" / f"{k}.json").read_text())["rings"]
z = np.array([(swing(L[25:75, 0]), L[25:75, 3].sum() / L[25:75, 0].sum(), L[25:75, 1].mean(), s) for s, R in D2["firm-0.1"].items() for x in R for L in [np.array(x["log"])] if len(L) >= 75]); o = dict(G1=partial(z[:, 0], z[:, 1], z[:, 2], z[:, 3])); hi = z[:, 0] > np.median(z[:, 0]); o["G1"]["boxes"] = len(set(z[:, 3])); o["G2"] = float(z[hi, 1].mean() / z[~hi, 1].mean() - 1)
for v in D2.values():
    for s in v: v[s] = [x for x in v[s] if x["fate"] != "joined"]
D.update(D2); o["G3"] = comp("firm-20.0", "firm-0.1"); o["fates"] = {a: {f: sum(x["fate"] == f for R in v.values() for x in R) for f in ("kept", "closed", "branched", "gone")} for a, v in D2.items()}
for k, x in o.items(): print(k, x)
(H / "result2.json").write_text(json.dumps(o, indent=1))
