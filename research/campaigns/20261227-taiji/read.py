"""read.py : the lines of PLAN.json -> result.json"""
import json
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; D = {f.stem: json.loads(f.read_text()) for f in sorted((H / "evidence").glob("*.json"))}; L = {}
G = {g: {k: r for k, r in D.items() if k.rsplit("-", 1)[0] == g} for g in ("beat", "nobeat", "oil", "oilflow", "flat")}
go = lambda r, w="real": [x for q in r[w] for x in q["going"]]; n = {g: {k: (len(go(r)), len(go(r, "chance"))) for k, r in v.items()} for g, v in G.items()}
def many(g): z = list(n[g].values()); a, c = (sum(q[i] for q in z) for i in (0, 1)); return [bool(sum(q[0] > 0 for q in z) >= len(z) - 1 and a >= 3 * max(c, 1)), f"real {a}, chance {c}", n[g]]
L["T1 beat"] = many("beat"); L["T2 not elsewhere"] = [all(sum(q[0] > 0 for q in n[g].values()) <= 1 for g in ("nobeat", "oil", "oilflow")), {g: n[g] for g in ("nobeat", "oil", "oilflow")}]
X = [x for r in G["beat"].values() for x in go(r)]; h = sum(x["hand"] for x in X); L["T3 both hands"] = [None if len(X) < 12 else bool(max(h, len(X) - h) <= .75 * len(X)), h, len(X) - h]
e = sum(x["eyes"] >= .5 for x in X); L["T4 no eyes"] = [None if len(X) < 12 else bool(e <= .1 * len(X)), f"{e}/{len(X)}"]; L["T5 flat"] = many("flat")
L["told: full turns, median and most"] = {g: (float(np.median(q)), max(q)) for g in G if (q := [round(abs(x["turned"]) / 360, 1) for r in G[g].values() for x in go(r)])}; L["told: still going at the end"] = {g: [sum(x["last"] >= r["frames"] - 3 for r in G[g].values() for x in go(r)), sum(len(go(r)) for r in G[g].values())] for g in ("beat", "flat")}
L["told: most turned in degrees, also those that do not count"] = {g: [max(q["most"] for q in r["real"]) for r in v.values()] for g, v in G.items()}; L["told: radius"] = {g: {R: sum(x["R"] == R for r in G[g].values() for x in go(r)) for R in (6, 8, 10, 13)} for g in ("beat", "flat")}; L["boxes ok"] = {k: r["ok"] for k, r in D.items()}
for k, x in L.items(): print(k, json.dumps(x)[:900])
(H / "result.json").write_text(json.dumps(L, indent=1))
