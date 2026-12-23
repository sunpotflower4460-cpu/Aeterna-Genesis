"""readout.py : the registered reading of evidence/ against PLAN.json -> result.json"""
import itertools, json
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; P = json.loads((H / "PLAN.json").read_text()); R = {p.stem: json.loads(p.read_text()) for p in (H / "evidence").glob("*.json")}
print("missing:", sorted(set(P["cases"]) - set(R)), "not in the plan:", sorted(set(R) - set(P["cases"])))
G = {}
for k in P["cases"]:
    if k in R and not k.startswith("flat"): G.setdefault(k.rsplit("-", 1)[0], []).append(R[k])
out = {}
for g, rs in G.items():
    ds = [d for r in rs for d in r["donuts"]]; kept = [d for d in ds if d["kept"]]; j = [d["breath"] for d in ds if d["breath"]]
    ev = [float(np.std(c) / np.mean(c)) for c in ([d["c_end"] for d in r["donuts"] if d["kept"]] for r in rs) if len(c) > 1]
    fs = [o for r in rs for o in r["fates"]]; al = [o for o in fs if not o["merged"]]
    kinds = {s: {e: sum(o["start"] == s and o["end"] == e for o in al) for e in ("solid", "donut", "net", "gone")} | {"merged": sum(o["start"] == s and o["merged"] for o in fs)} for s in ("solid", "donut", "net")}
    out[g] = dict(boxes=len(rs), born=len(ds), kept=len(kept), per_box=[[r["n_first"], r["n_kept"], r["plain_end"]] for r in rs], share=round(len(kept) / len(ds), 3) if ds else None, breath_judged=len(j), breath_yes=sum(b["yes"] for b in j), uneven=round(float(np.mean(ev)), 4) if ev else None, uneven_boxes=len(ev), drift_max=max((d["drift"] for d in kept), default=None), unmerged=len(al), same_kind=round(sum(o["start"] == o["end"] for o in al) / len(al), 3) if al else None, kinds=kinds)
    print(g, json.dumps(out[g]))
a = np.array([[r["n_first"], r["n_kept"]] for r in G["fed"]]); b = np.array([[r["n_first"], r["n_kept"]] for r in G["still"]])
def diff(s):
    s = np.array(s)[:, None]; x, y = np.where(s, b, a).sum(0), np.where(s, a, b).sum(0); return x[1] / x[0] - y[1] / y[0] if x[0] and y[0] else np.nan
d0 = diff([0] * len(a)); null = np.array([diff(s) for s in itertools.product((0, 1), repeat=len(a))]); up, lo = float((null >= d0 - 1e-12).mean()), float((null <= d0 + 1e-12).mean())
out["main"] = dict(diff=round(float(d0), 4), p_helps=up, p_hurts=lo, verdict="eating helps" if d0 >= .25 and up < .05 else "eating hurts" if d0 <= -.25 and lo < .05 else "no difference shown"); print(out["main"])
out["flat"] = {k: R[k]["pieces_rings"][-1] for k in P["cases"] if k.startswith("flat") and k in R}; print(out["flat"])
(H / "result.json").write_text(json.dumps(out, indent=1))
