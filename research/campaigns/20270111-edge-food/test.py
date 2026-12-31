"""test.py [DIR] : the registered lines L1-L7 (PLAN.json)"""
import json, sys, numpy as np
from pathlib import Path
from collections import defaultdict
from scipy.stats import spearmanr
from edge import own
H = Path(__file__).resolve().parent; d = sys.argv[1] if len(sys.argv) > 1 else "evidence"; R = [json.loads(f.read_text()) for f in sorted((H / d).glob("*.json")) if "params" in f.read_text()[:4000]]
Q = []
for r in R:
    P = r["params"]; feed, mid, _ = r["case"].split("-")
    for b in r["bodies"]:
        if b["end"] != "kept": continue
        x = np.array(b["X"]); s = own.rises(x[-375:], 0); sw = float(np.ptp(x[-200:])); g = np.diff(s); beat = len(s) >= 3 and sw >= .1
        Q.append(dict(seed=P["seed"], feed=feed, mid=mid, kind=b["kind"], at=b["at"], cells=b["cells"][-1], near=b["depth"][0], depth=b["depth"][1], A=float(np.mean(b["A"][-20:])), B=float(np.mean(b["B"][-20:])), beat=beat, slow=(not beat) and sw >= .1 and len(s) >= 1, swing=sw, spacing=float(np.mean(g[-3:])) if beat else np.nan, first=float(g[0]) if beat else np.nan))
print(len(R), "boxes, all ok:", all(r["ok"] for r in R), "| same soap as the old world:", [round(r["same"], 2) for r in R]); W = {q["seed"] for q in Q}
S = [q for q in Q if q["kind"] in ("ring", "ball") and q["cells"] < 1300]
def share(feed, lo, hi, kinds=("ring", "ball")): v = [q["beat"] for q in S if q["feed"] == feed and lo <= q["A"] <= hi and q["kind"] in kinds]; return len(v), float(np.mean(v)) if v else np.nan
Z = [("lean", .30, 9, 1), ("lean", 0, .22, 0), ("rich", .40, .62, 1), ("rich", .95, 9, 0)]; ok = []
for f, lo, hi, w in Z: n, s = share(f, lo, hi); ok.append(n >= 8 and (s >= .85 if w else s <= .10)); print("L1 %s A %.2f-%.2f: %d bodies, share that beat %.2f (rings %s, balls %s)" % (f, lo, hi, n, s, "%d %.2f" % share(f, lo, hi, ("ring",)), "%d %.2f" % share(f, lo, hi, ("ball",))))
print("L1 MAIN ->", "THE BEAT LIVES IN A BAND OF FOOD" if all(ok) and len(W) >= 5 else "NOT SHOWN", ok)
pr = []
for a in S:
    if a["feed"] != "lean" or a["depth"] >= 3.5: continue
    for b in S:
        if b["feed"] == "rich" and b["seed"] == a["seed"] and b["mid"] == a["mid"] and b["kind"] == a["kind"] and np.linalg.norm((np.array(a["at"]) - b["at"] + 24) % 48 - 24) < 5: pr.append((a["beat"], b["beat"], a["kind"])); break
n = len(pr); k = sum(a and not b for a, b, _ in pr); print("L2 same body, same place near the edge (depth < 3.5), lean and rich:", n, "pairs; beats in lean and not in rich", k, "both", sum(a and b for a, b, _ in pr), "neither", sum((not a) and not b for a, b, _ in pr), "->", "MORE FOOD STOPS THE BEAT AT THE EDGE" if n >= 15 and k >= .85 * n else "not shown")
v = []
for r in R:
    if r["case"].startswith("lean"): s = [q["spacing"] for q in S if q["beat"] and q["feed"] == "lean" and q["seed"] == r["params"]["seed"] and q["mid"] == r["case"].split("-")[1]]; v.append((round(min(s)), round(max(s)), round(max(s) / min(s), 2)) if len(s) > 2 else None)
print("L3 fastest and slowest beat in one lean box:", v, "->", "MANY CLOCKS IN ONE BOX" if v and all(x and x[2] >= 1.3 for x in v) else "not in all")
out = defaultdict(list)
for r in R:
    f, m, _ = r["case"].split("-")
    if m != "bag": continue
    g = r["big"]["track"]; T = r["params"]["T"]; u = lambda k, a, b: float(np.mean([z[k + "in"] - z[k + "out"] for z in g if a <= z["t"] < b and k + "in" in z] or [np.nan])); z = lambda k: float(np.mean([z[k] for z in g if z["t"] >= T - 300 and k in z] or [np.nan])); sh = min(q["shut"] for q in g if q["t"] > T - 400); out[f].append((sh > 50 and r["big"]["depth"][0] >= 1, u("X", 600, 900), u("X", T - 300, 9999), z("Yin") / z("Yout"), z("Ain"), z("Aout")))
for f, o in out.items(): print("L4", f, "[closed and off the edge, X in-out 600-900, last 300, Y in/out, A in, A out]"); [print("    ", q[0], np.round(q[1:], 3).tolist()) for q in o]
al = [q for o in out.values() for q in o if q[0]]; print("L4 ->", len(al), "bags;", "A LASTING DIFFERENCE" if len(al) >= 8 and all(abs(q[2]) >= .3 and abs(q[2]) >= .8 * abs(q[1]) and q[1] * q[2] > 0 for q in al) else "not in all", "| Y in/out > 1.1 in", sum(q[3] > 1.1 for q in al))
ra = []
for w in sorted(W):
    for f in ("lean", "rich"):
        b = [q for q in Q if q["seed"] == w and q["feed"] == f and q["mid"] == "bag" and q["kind"] == "bag"]; c = [q for q in Q if q["seed"] == w and q["feed"] == f and q["mid"] == "ring" and q["kind"] == "ring"]
        if not b or not c: print("L5", w, f, "bag or ring missing"); continue
        b = max(b, key=lambda q: q["depth"]); c = max(c, key=lambda q: q["depth"]); ra.append(b["A"] / c["A"]); print("L5 in the middle, %d %s: bag A %.3f %s swing %.2f | ring A %.3f %s swing %.2f | depth %.1f %.1f" % (w, f, b["A"], "beats" if b["beat"] else "slow" if b["slow"] else "no beat", b["swing"], c["A"], "beats" if c["beat"] else "slow" if c["slow"] else "no beat", c["swing"], b["depth"], c["depth"]))
print("L5 A of bag / A of ring in the middle:", np.round(ra, 2), "->", "the bag gets less" if len(ra) >= 8 and np.mean(np.array(ra) < 1) >= .9 else "no clear difference")
g = [r_["end"] for r in R for r_ in r["bodies"] if r_["kind"] == "ring"]; h = [r_["end"] for r in R for r_ in r["bodies"] if r_["kind"] == "bag"]; print("L6 rings of t=400 still rings at the end: %d of %d; bags %d of %d" % (g.count("kept"), len(g), h.count("kept"), len(h)))
s = [(q["A"], q["spacing"]) for q in S if q["feed"] == "lean" and q["kind"] == "ball" and q["beat"]]; c = spearmanr(*zip(*s))[0] if len(s) > 4 else np.nan; print("L7 lean small balls, food A against time between beats:", len(s), "rank correlation %.2f" % c, "->", "LESS FOOD, SLOWER BEAT" if len(s) >= 12 and c <= -.6 else "not shown")
if "-v" in sys.argv: [print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in q.items() if k not in ("at",)}) for q in sorted(Q, key=lambda q: (q["feed"], q["A"]))]
