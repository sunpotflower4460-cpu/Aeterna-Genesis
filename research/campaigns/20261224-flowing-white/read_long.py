"""read_long.py : registered reading of PLAN_long.json (N1, N2, N3, N3b) and the check of the first 400 -> result_long.json. Listed besides: when rings were lost."""
import json
import numpy as np
from read import H, c
S = range(225701, 225711); A = {s: json.loads((H / "evidence" / f"thin-{s}.json").read_text()) for s in S}; B = {s: json.loads((H / "evidence_long" / f"long-{s}.json").read_text()) for s in S}; o = {}
P = [(s, x, y) for s in S for x, y in zip(A[s]["rings"], B[s]["rings"])]; o["check"] = dict(ok=all(B[s]["ok"] for s in S), same_number=all(len(A[s]["rings"]) == len(B[s]["rings"]) for s in S), same_logs=all(np.array_equal(x["log"], y["log"][:len(x["log"])]) for _, x, y in P), same_fate_before_400=all((x["fate"], x["t"]) == (y["fate"], y["t"]) for _, x, y in P if x["fate"] != "kept"))
K = [(s, y, np.array(y["log"])) for s, x, y in P if x["fate"] == "kept"]; L = [(s, y, l) for s, y, l in K if y["fate"] == "kept"]; m = lambda l, a, b: l[(a - 100) // 4:(b - 100) // 4]; T = lambda l: m(l, *(300, 400)); sd = lambda v: float((v - np.polyval(np.polyfit(np.arange(len(v)), v, 1), np.arange(len(v)))).std() / v.mean()); sh = lambda v: float((v.max() - v.min()) / v.mean())
o["N1"] = dict(kept400=len(K), kept800=len(L), share=len(L) / len(K), boxes=len({s for s, *_ in L}), lost=sorted((y["t"], y["fate"]) for _, y, _ in K if y["fate"] != "kept"))
if L:
    t = c["through"]; q = [(m(l, 400, 600)[:, t].mean(), m(l, 600, 800)[:, t].mean()) for *_, l in L]; o["N2"] = dict(same=sum(a * b > 0 for a, b in q), of=len(q)); r = [sd(m(l, 700, 800)[:, 0]) / sd(m(l, 300, 400)[:, 0]) for *_, l in L]; o["N3"] = dict(ok=sum(x >= .5 for x in r), of=len(r), ratio=[round(x, 2) for x in r]); r = [sh(m(l, 650, 800)[:, 0]) / sh(m(l, 250, 400)[:, 0]) for *_, l in L]; o["N3b"] = dict(ok=sum(x >= .5 for x in r), of=len(r), ratio=[round(x, 2) for x in r], shrink=[round(sh(m(l, 650, 800)[:, 0]), 2) for *_, l in L])
o["soap at 400 and 800"] = [[round(float(m(l, 280, 400)[:, 0].mean())), round(float(m(l, 680, 800)[:, 0].mean()))] for *_, l in L]
for k, v in o.items(): print(k, v)
(H / "result_long.json").write_text(json.dumps(o, indent=1, default=int))
