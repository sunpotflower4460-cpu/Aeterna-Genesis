"""read.py [DIR] : the lines of PLAN.json -> result.json"""
import json, sys
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; PL = json.loads((H / "PLAN.json").read_text())
def look(r):
    P, T0, T = r["params"], r["params"].get("T0", 100), r["params"]["T"]; R = [x for x in r["tracks"] if x["kind"] == "ring"]; K = [x for x in R if x["end"] == "kept"]; b = r["box"]; m = lambda s, a, c: float(np.mean(s[(a - T0) // 4:(c - T0) // 4])); i0, i1 = 100, len(b["useA_in"])
    o = dict(ok=r["ok"], rings100=len(r["rings"]), kept100=sum(x["fate"] == "kept" for x in r["rings"]), rings200=len(R), kept=len(K), ends=[(x["end"], x["t"]) for x in R if x["end"] != "kept"], beating=sum(x["beat"]["beats"] for x in K), beats=[x["beat"]["n"] for x in K], spacing=round(float(np.median(np.concatenate([np.diff(x["beat"]["at"]) for x in K if x["beat"]["n"] > 1] or [[np.nan]]))), 1), balls=sum(x["kind"] == "ball" for x in r["tracks"]), balls_kept=sum(x["kind"] == "ball" and x["end"] == "kept" for x in r["tracks"]))
    if T >= 1600: o["size"] = [[round(m(x["soap"], 700, 880)), round(m(x["soap"], 1420, 1600))] for x in K]
    o["lost_at"] = float(np.median([x["t"] if x["end"] != "kept" else T for x in R])) if R else None; o["late_beats"] = sum(any(a + T0 > 600 for a in x["beat"]["at"]) for x in r["tracks"]); o["use_per_soap"] = float(np.sum(b["useA_in"][i0:i1]) / max(np.sum(b["inside"][i0:i1]), 1e-9)); u = np.sum(b["useA_in"][i0:i1]); o["flow_share"] = float(np.sum(b["flowA_in"][i0:i1]) / u) if u > 0 else None; o["soap_end"] = b["soap"][-1]; o["cells_end"] = b["cells"][-1]; return o
def lines(o):
    g = lambda q: [v for k, v in o.items() if k.rsplit("-", 1)[0] == q]; s = lambda q, k: sum(v[k] for v in g(q)); fr = lambda a, b: a / b if b else 0.; L = {}; A = g("alive"); S = g("still"); d = [abs(b / a - 1) for v in A for a, b in v.get("size", [])]
    L["L1"] = [bool(fr(s("alive", "kept"), s("alive", "rings200")) >= .8 and sum(v["kept"] > 0 for v in A) >= 5), f'{s("alive", "kept")}/{s("alive", "rings200")}, boxes {sum(v["kept"] > 0 for v in A)}/{len(A)}']; L["L2"] = [bool(d and np.median(d) <= .1), f"median {np.median(d) if d else np.nan:.3f}, most {max(d, default=np.nan):.3f}"]
    L["L4"] = [fr(s("nomake", "kept100"), s("nomake", "rings100")) <= .1, f'{s("nomake", "kept100")}/{s("nomake", "rings100")}']; L["L5"] = [fr(s("nofood", "kept100"), s("nofood", "rings100")) <= .1 and s("nofood", "late_beats") == 0, f'{s("nofood", "kept100")}/{s("nofood", "rings100")}, pieces with a beat after 600: {s("nofood", "late_beats")}']
    sp = np.nanmedian([v["spacing"] for v in A]) if A else np.nan; L["L6"] = [bool(fr(s("alive", "beating"), s("alive", "kept")) >= .8 and 150 <= sp <= 210 and fr(s("still", "beating"), s("still", "kept")) <= .1), f'alive {s("alive", "beating")}/{s("alive", "kept")}, spacing {sp}; still {s("still", "beating")}/{s("still", "kept")}']
    q = [a["use_per_soap"] / b["use_per_soap"] for a, b in zip(A, S)]; L["L7"] = ["brings" if q and np.mean(q) >= 1.03 and sum(x > 1 for x in q) >= 5 else "does not" if q and all(.97 <= x <= 1.03 for x in q) else "undecided", [round(x, 4) for x in q]]
    e = [a["lost_at"] - b["lost_at"] for a, b in zip(g("edgebeat"), g("edgestill")) if a["lost_at"] and b["lost_at"]]; L["L8"] = ["helps" if len(e) == 3 and all(x >= 100 for x in e) else "harms" if len(e) == 3 and all(x <= -100 for x in e) else "undecided", e, [v["lost_at"] for v in g("edgebeat")], [v["lost_at"] for v in g("edgestill")]]
    for n, q in (("L9", "selfborn"), ("L10", "flow"), ("L11", "fine")): L[n] = [fr(s(q, "kept"), s(q, "rings200")) >= .8 and fr(s(q, "beating"), s(q, "kept")) >= .8, f'kept {s(q, "kept")}/{s(q, "rings200")}, beating {s(q, "beating")}, spacing {[v["spacing"] for v in g(q)]}']
    L["L10"] += ["flow share " + str([round(v["flow_share"], 5) for v in g("flow")])]
    if g("fine") and A: L["L11"][0] = bool(L["L11"][0] and abs(g("fine")[0]["spacing"] / A[0]["spacing"] - 1) <= .1)
    L["(a)"] = "yes: food passing through" if L["L5"][0] and L["L6"][0] and L["L9"][0] else "cannot be decided"; L["(i)"] = "yes" if (L["L7"][0], L["L8"][0]) == ("brings", "helps") else "no, in this law" if L["L7"][0] == "does not" and L["L8"][0] != "helps" else "cannot be decided"; L["(u)"] = "yes, in this law" if all(L[k][0] for k in ("L1", "L2", "L4")) else "cannot be decided"; return L
if __name__ == "__main__":
    D = H / "evidence"; o = {k: look(json.loads((D / f"{k}.json").read_text())) for k in PL["cases"] if (D / f"{k}.json").exists()}; L = lines(o); print(len(o), "of", len(PL["cases"]))
    for k, v in o.items(): print(k, json.dumps(v))
    for k, v in L.items(): print(k, v)
    if len(o) == len(PL["cases"]): (H / "result.json").write_text(json.dumps(dict(cases=o, lines=L), indent=1, default=lambda v: v.item()))
