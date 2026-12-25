"""read.py : the lines of PLAN.json -> result.json"""
import json
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; f = H / "PLAN.json"; PL = json.loads(f.read_text()) if f.exists() else {}
def look(r):
    b, T = r["box"], r["params"]["T"]; g = lambda k, i, j=None: np.array(b[k][i:j], float); R = [x for x in r["tracks"] if x["kind"] == "ring"]; K = [x for x in R if x["end"] == "kept"]; i, j = 51, 151; X, A = g("Xin", i, j), g("Ain", i, j)
    return dict(ok=bool(r["ok"]), rings100=len(r["rings"]), rings=len(R), kept=len(K), ends=[(x["end"], x["t"]) for x in R if x["end"] != "kept"], lost_at=float(np.median([T if x["end"] == "kept" else x["t"] for x in R])) if R else None, beating=sum(x["beat"]["n"] >= 3 and any(a + 200 > .6 * T for a in x["beat"]["at"]) for x in K), beats=[x["beat"]["n"] for x in K], per_soap=float(g("useA_in", i, j).sum() / g("inside", i, j).sum()), link=float(np.corrcoef(X, A)[0, 1]), swing=float(X.std() / X.mean()), cells600=b["cells"][150], cells_end=b["cells"][-1], ring_soap_600=[x["soap"][100] for x in R if len(x["soap"]) > 100])
def lines(o):
    S = sorted({k.rsplit("-", 1)[1] for k in o if k.startswith("fed")}); v = lambda g, k: [o[f"{g}-{s}"][k] for s in S]; L = {}; n = len(S)
    a, m, z = (v(f"fed_{q}", "link") for q in ("now", "avg", "none")); L["P1"] = [bool(sum(x > y and x >= .6 for x, y in zip(a, m)) >= 5), np.round([a, m, z], 2).tolist()]
    def q(g): r = np.array(v(f"{g}_now", "per_soap")) / np.array(v(f"{g}_avg", "per_soap")); return ["brings" if r.mean() >= 1.03 and (r > 1).sum() >= 5 else "takes" if r.mean() <= .97 and (r < 1).sum() >= 5 else "nothing" if (abs(r - 1) <= .03).all() else "undecided", r.round(4).tolist()]
    L["P2"] = q("fed"); L["P2 hungry (told, not a line)"] = q("hungry"); e = np.array([(x or np.nan) - (y or np.nan) for x, y in zip(v("hungry_now", "lost_at"), v("hungry_avg", "lost_at"))]); e = e[np.isfinite(e)]
    L["P3"] = ["helps" if len(e) >= 5 and (e > 0).sum() >= len(e) - 1 and np.median(e) >= 50 else "harms" if len(e) >= 5 and (e < 0).sum() >= len(e) - 1 and np.median(e) <= -50 else "undecided", e.tolist()]
    for k, g in (("P4", "fed_now"), ("P4 avg", "fed_avg"), ("P4 none", "fed_none")): K, N = sum(v(g, "kept")), sum(v(g, "rings")); L[k] = [bool(N and K / N >= .8 and sum(v(g, "beating")) >= .8 * K), f'kept {K}/{N}, beating late {sum(v(g, "beating"))}']
    for g in ("plus", "half"): L[g + " (told, not a line)"] = [(k[-6:], round(o[k]["per_soap"] / o[k.replace("now", "avg")]["per_soap"], 4), "link", round(o[k]["link"], 2), round(o[k.replace("now", "avg")]["link"], 2)) for k in o if k.startswith(g + "_now")]
    L["answer"] = "the beat brings food and keeps the ring" if (L["P1"][0], L["P2"][0], L["P3"][0]) == (True, "brings", "helps") else "in and out with the beat, but nothing more in all" if L["P1"][0] and L["P2"][0] in ("nothing", "takes") and L["P3"][0] != "helps" else "cannot be decided"; return L
if __name__ == "__main__":
    o = {k: look(json.loads((H / "evidence" / f"{k}.json").read_text())) for k in PL["cases"] if (H / "evidence" / f"{k}.json").exists()}
    for k, x in o.items(): print(k, json.dumps(x))
    print(len(o), "of", len(PL["cases"]))
    if len(o) == len(PL["cases"]):
        L = lines(o); [print(k, x) for k, x in L.items()]; (H / "result.json").write_text(json.dumps(dict(cases=o, lines=L), indent=1))
