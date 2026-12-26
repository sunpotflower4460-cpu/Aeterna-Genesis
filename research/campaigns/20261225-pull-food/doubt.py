"""doubt.py : after the lines were read (not registered) -> analysis/doubt.txt"""
import json, numpy as np
from read import H
S = range(226001, 226007); L = lambda k: json.loads((H / "evidence" / f"{k}.json").read_text()); out = []
def p(*a): out.append(" ".join(map(str, a))); print(*a)
G = lambda r, k, i, j: np.array(r["box"][k][i:j], float)
p("1. least u, ok of all:", sum(L(f.stem)["ok"] for f in (H / "evidence").glob("*.json")), "of", len(list((H / "evidence").glob("*.json"))))
p("2. eaten per soap now/avg in other windows")
for g, w in (("fed", ((51, 101), (76, 126), (101, 151), (151, 201), (201, 250), (51, 250))), ("hungry", ((51, 101), (101, 151), (51, 151)))):
    for i, j in w:
        q = lambda k: G(L(k), "useA_in", i, j).sum() / G(L(k), "inside", i, j).sum(); p(" ", g, i * 4, j * 4 - 4, np.round([q(f"{g}_now-{s}") / q(f"{g}_avg-{s}") for s in S], 3))
p("3. all food A eaten inside soap (not per soap), t 204-600, now/avg | now/none | avg/none ; soap cells now/avg | now/none")
for g in ("fed", "hungry"):
    f = lambda q, k: np.array([G(L(f"{q}-{s}"), k, 51, 151).sum() for s in S]); n, a = f(f"{g}_now", "useA_in"), f(f"{g}_avg", "useA_in"); z = f("fed_none", "useA_in"); c, d, e = (f(q, "cells") for q in (f"{g}_now", f"{g}_avg", "fed_none")); p(" ", g, np.round(n / a, 3), np.round(n / z, 3) if g == "fed" else "", np.round(a / z, 3) if g == "fed" else "", "; cells", np.round(c / d, 3), np.round(c / e, 3) if g == "fed" else "")
p("4. A flowing into soap by spreading and pull (spreadA_in, box mean per step), t 204-600: mean, least, most ; share of time it flows OUT ; A inside soap (mean of its cells): least, most ; link of the inflow with X inside, best shift of the inflow (time units, + = inflow later)")
for g in ("fed_now", "fed_avg", "fed_none"):
    for s in S: r = L(f"{g}-{s}"); q = G(r, "spreadA_in", 51, 151); a = G(r, "Ain", 51, 151); X = G(r, "Xin", 51, 151); C = [(np.corrcoef(X, G(r, "spreadA_in", 51 + k, 151 + k))[0, 1], 4 * k) for k in range(-24, 25 if "none" not in g else 1)]; p(" ", g, s, q.mean().round(5), q.min().round(5), q.max().round(5), ";", (q < 0).mean().round(2), ";", a.min().round(3), a.max().round(3), ";", round(C[24][0], 2), "best", round(max(C)[0], 2), "at", max(C)[1])
p("5. hungry: only closed rings (joined left out), median time now, avg ; soap of a ring at its last record ; all closing times")
for g in ("now", "avg"): p(" ", g, "last soap", np.percentile([x["soap"][-1] for s in S for x in L(f"hungry_{g}-{s}")["tracks"] if x["kind"] == "ring" and x["end"] == "closed"], (0, 10, 50, 90, 100)).round(), "times", sorted(x["t"] for s in S for x in L(f"hungry_{g}-{s}")["tracks"] if x["kind"] == "ring" and x["end"] == "closed"))
p(" ", [tuple(float(np.median([x["t"] if x["end"] == "closed" else 1400 for x in L(f"hungry_{g}-{s}")["tracks"] if x["kind"] == "ring" and x["end"] in ("closed", "kept")])) for g in ("now", "avg")) for s in S])
p("6. time from the last X peak of the box to closing, hungry (and fed_now)")
for g in ("hungry_now", "hungry_avg", "fed_now"):
    q = []
    for s in S:
        r = L(f"{g}-{s}"); X = np.array(r["box"]["X"]); 
        for x in r["tracks"]:
            if x["kind"] == "ring" and x["end"] == "closed":
                y = np.array(x["X"]); k = len(y) - 1; w = y[max(0, k - 45):]; q.append(4 * (len(w) - 1 - int(w.argmax())))
    p(" ", g, sorted(q))
p("6b. closing time minus the nearest peak of X inside soap of the whole box ; the peaks")
from scipy.signal import find_peaks
for g in ("hungry_now", "hungry_avg", "fed_now"):
    q = []; w = []
    for s in S:
        r = L(f"{g}-{s}"); X = np.array(r["box"]["Xin"][50:]); k = 200 + 4 * find_peaks(X, prominence=.1 * X.mean())[0]; w.append(k.tolist())
        q += [int(x["t"] - k[abs(k - x["t"]).argmin()]) for x in r["tracks"] if x["kind"] == "ring" and x["end"] == "closed"]
    p(" ", g, sorted(q), "peaks", w)
p("7. biggest ball at 200 (cells) and rings lost, fed_now"); [p(" ", s, max(x["soap"][0] for x in L(f"fed_now-{s}")["tracks"] if x["kind"] == "ball"), [(x["end"], x["t"], x["soap"][-1]) for x in L(f"fed_now-{s}")["tracks"] if x["kind"] == "ring"], "| avg", [(x["end"], x["t"], x["soap"][-1]) for x in L(f"fed_avg-{s}")["tracks"] if x["kind"] == "ring"]) for s in S]
(H / "analysis" / "doubt.txt").write_text("\n".join(out) + "\n")
