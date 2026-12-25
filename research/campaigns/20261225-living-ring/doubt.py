"""doubt.py : after the lines were read (not registered) -> analysis/doubt.txt"""
import json, numpy as np
from read import H
S1, S2 = range(225801, 225807), range(225901, 225907); L = lambda d, k: json.loads((H / d / f"{k}.json").read_text()); out = []
def p(*a): out.append(" ".join(map(str, a))); print(*a)
for a, b, d, S, i, j in (("alive", "still", "evidence", S1, 100, 401), ("edgebeat", "edgequiet", "evidence2", S2, 50, 100)):
    q = []
    for s in S: x, y = L(d, f"{a}-{s}")["box"], L(d, f"{b}-{s}")["box"]; f = lambda r, k: sum(r[k][i:j]) / sum(r["inside"][i:j]); q.append([f(x, "useA_in") / f(y, "useA_in"), f(x, "useB_in") / f(y, "useB_in") / (2.1 / 1.6), f(x, "X") / f(y, "X")])
    p(a, "/", b, "per soap, t", i * 4, "-", (j - 1) * 4, ": food A, food B divided by its supply 2.1/1.6, X\n", np.round(q, 3))
C = {True: [], False: []}
for d, gs, S in (("evidence", ("alive", "edgebeat", "still", "edgestill"), S1), ("evidence2", ("edgebeat", "edgequiet", "quiet"), S2)):
    for g in gs:
        for s in S:
            if (H / d / f"{g}-{s}.json").exists(): C[g in ("alive", "edgebeat")] += [x["soap"][-1] for x in L(d, f"{g}-{s}")["tracks"] if x["kind"] == "ring" and x["end"] == "closed"]
for k, v in C.items(): p("soap of a ring at its last record before closing,", "beating" if k else "quiet", len(v), "rings: median", np.median(v), "10-90 %", np.percentile(v, (10, 90)).round(), "range", min(v), max(v))
for g in ("alive", "still"):
    for s in S1: r = L("evidence", f"{g}-{s}")["tracks"]; R = [x for x in r if x["kind"] == "ring"]; p(g, s, "largest ball at 200:", max(x["soap"][0] for x in r if x["kind"] == "ball"), "| rings lost", sum(x["end"] != "kept" for x in R), "of", len(R))
(H / "analysis" / "doubt.txt").write_text("\n".join(out) + "\n")
