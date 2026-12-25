"""read_sure.py : PLAN_sure.json, line by line -> result_sure.json"""
import json
import numpy as np
from pathlib import Path
from scipy.stats import fisher_exact
H = Path(__file__).resolve().parent; J = lambda k, d="evidence": json.loads((H / d / f"{k}.json").read_text()); BOX = range(225711, 225716)
def pieces(r, kind): return [x for x in r["tracks"] if x["kind"] == kind]
def look(rs, kind):
    T = [x for r in rs for x in pieces(r, kind)]; G = [x for x in T if x["end"] == "kept" or x["beat"]["beats"]]; b = [x for x in G if x["beat"]["beats"]]; per = [np.diff(x["beat"]["at"]).mean() for x in b]; two = [x["beat"]["height"][-1] / x["beat"]["height"][0] for x in G if x["beat"]["n"] >= 2]
    return dict(there=len(T), judged=len(G), beating=len(b), lost={q: sum(x["end"] == q for x in T) for q in {x["end"] for x in T} - {"kept"}}, last_over_first=round(float(np.median(two)), 3) if two else None, period=round(float(np.median(per)), 1) if per else None, period_range=[round(float(min(per)), 1), round(float(max(per)), 1)] if per else None, height=round(float(np.median([np.mean(x["beat"]["height"]) for x in b])), 3) if b else None)
ok = lambda q: q["judged"] > 0 and q["beating"] >= .8 * q["judged"] and q["last_over_first"] is not None and q["last_over_first"] >= .9
if __name__ == "__main__":
    o = {}
    for f in ("flow", "none"):
        rs = [J(f"{f}-{s}") for s in BOX]; each = [look([r], "ring") for r in rs]; o[f] = dict(rings=look(rs, "ring"), balls=look(rs, "ball"), boxes=[(q["beating"], q["judged"], q["there"]) for q in each], boxes_ok=sum(q["judged"] > 0 and q["beating"] >= q["judged"] / 2 for q in each), rings100=[[x["fate"] for x in r["rings"]].count("kept") for r in rs], of=[len(r["rings"]) for r in rs], lost100=[[(x["fate"], x["t"]) for x in r["rings"] if x["fate"] != "kept"] for r in rs], speed=[round(r["speed"], 4) for r in rs]); o[f]["pass"] = bool(ok(o[f]["rings"]) and o[f]["boxes_ok"] >= 4)
    a, b, c, d = (sum(o["flow"]["rings100"]), sum(o["flow"]["of"]), sum(o["none"]["rings100"]), sum(o["none"]["of"])); o["S5"] = dict(flow=[a, b], none=[c, d], passed=a >= 2 / 3 * b, fisher_p=round(float(fisher_exact([[a, b - a], [c, d - c]])[1]), 3))
    F = J("fine-flow-225701"); q = look([F], "ring"); old = look([J("B1.9-flow-225701", "pilots")], "ring"); o["fine"] = dict(rings=q, balls=look([F], "ball"), same_box_48=old, kept=[(x["fate"], x["t"]) for x in F["rings"]], passed=bool(ok(q) and abs(q["period"] / old["period"] - 1) <= .1))
    L = J("long-flow-225701"); T = pieces(L, "ring"); K = [x for x in T if x["end"] == "kept"]; good = [x for x in K if x["beat"]["n"] >= 10 and x["beat"]["height"][-1] >= .9 * x["beat"]["height"][0]]; o["long"] = dict(there=len(T), kept=len(K), good=len(good), ends=[(x["end"], x["t"]) for x in T], n=[x["beat"]["n"] for x in T], heights=[[x["beat"]["height"][0], x["beat"]["height"][-1]] if x["beat"]["n"] else None for x in T], balls=look([L], "ball"), passed=bool(len(K) >= len(T) / 2 and len(good) == len(K) and K))
    P = J("B1.9-flow-225701", "pilots"); o["dye_harmless_to_800"] = all(x["log"] == y["log"][:len(x["log"])] for x, y in zip(P["rings"], L["rings"])) and P["Xmean"] == L["Xmean"][:len(P["Xmean"])] and P["box"] == L["box"][:len(P["box"])]
    D = [x for x in L["rings"] if x["fate"] == "kept"]; o["dye"] = {t: [x["dye"][(t - 100) // 4] for x in D] for t in (400, 800, 1200, 1600)}; o["dye_substeps"], o["dye_least_rho"] = L["substeps"], L["least_rho"]
    o["dye_replaced"] = [sum(x["dye"][-1][j] <= .1 for x in D) for j in range(5)]; o["dye_all_five"] = sum(max(x["dye"][-1]) <= .1 for x in D); n3 = 48 ** 3   # log soap = sum(2 rho - .5) (first version took it for rho - .5; corrected after the first reading, no line uses it)
    o["dye_floor"] = [[round(float((x["log"][0][0] / 2 + x["log"][0][1] * (.25 + s)) / (n3 * (.04 + s))), 4) for s in (.2, .4)] for x in D]
    sw = lambda x, m: (lambda s: round(float(np.ptp(s - np.polyval(np.polyfit(np.arange(len(s)), s, 1), np.arange(len(s)))) / s.mean()), 4))(np.array(x["log"])[-m:, 0]); o["size_swing_last_180"] = dict(flow=[sw(x, 45) for s in BOX for x in J(f"flow-{s}")["rings"] if x["fate"] == "kept"], none=[sw(x, 45) for s in BOX for x in J(f"none-{s}")["rings"] if x["fate"] == "kept"], long=[sw(x, 45) for x in D])
    o["pass"] = dict(S1=o["flow"]["pass"], S2=o["none"]["pass"], S3=o["fine"]["passed"], S4=o["long"]["passed"], S5=bool(o["S5"]["passed"])); o["BEAT IS REAL"] = all(o["pass"][q] for q in ("S1", "S3", "S4")); (H / "result_sure.json").write_text(json.dumps(o, indent=1))
    for k, v in o.items(): print(k, "=", json.dumps(v))
