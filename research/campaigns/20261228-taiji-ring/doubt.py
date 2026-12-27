"""doubt.py : after the fact, not registered"""
import json
import numpy as np
from pathlib import Path
from hold import hold
H = Path(__file__).resolve().parent; D = {d: {f.stem: json.loads(f.read_text()) for f in sorted((H / d).glob("*.json"))} for d in ("evidence", "check", "edge")}; G = lambda d, g: [o for k, o in D[d].items() if k.rsplit("-", 1)[0] == g]
W = [("evidence", g) for g in ("calm", "long", "storm", "wild")] + [("edge", g) for g in ("edge10", "edge11")]
print("1. taiji share of the cuts by roundness of the ring (frames with length >= 60): < .5 | .5-.8 | >= .8 ; share of round frames in which EVERY cut is a taiji")
for d, g in W:
    X = np.array([(l, a, q) for o in G(d, g) for r in o["rings"] for l, a, q in zip(r["L"], r["ok"], r["round"]) if l >= 60])
    if len(X): print("  ", g, [round(float(X[m, 1].mean()), 2) if (m := (X[:, 2] >= a) & (X[:, 2] < b)).any() else None for a, b in ((0, .5), (.5, .8), (.8, 2))], round(float((X[X[:, 2] >= .8, 1] == 1).mean()), 2) if (X[:, 2] >= .8).any() else None, "frames", len(X))
print("2. shrinking by itself: slope of R^2/2 in units of the law (R from the length), rings that shrank away, frames with roundness >= .8 and length >= 40")
for d, g in W:
    k = []
    for o in G(d, g):
        for r in o["rings"]:
            y = [(i, (l * .75 / 2 / np.pi) ** 2 / 2) for i, (l, q) in enumerate(zip(r["L"], r["round"])) if q >= .8 and l >= 40]
            if len(y) >= 10 and r["end"] == "shrank away": k.append(np.polyfit(*zip(*y), 1)[0])
    if k: print("  ", g, "rings", len(k), "median", round(float(np.median(k)), 2), "5-95 %", np.percentile(k, (5, 95)).round(2))
print("3. how long a ring lives (median, 95 %, most) and rings per frame in the second half")
for d, g in W:
    L = [len(r["L"]) for o in G(d, g) for r in o["rings"]]; n = [t[2] for o in G(d, g) for t in o["total"] if t[1] is not None and t[0] > o["params"]["T"] / 2]; m = [np.mean([x[1] for x in o["total"][-50:]]) / np.mean([x[1] for x in o["total"][100:150]]) for o in G(d, g)]
    if L: print("  ", g, np.median(L), np.percentile(L, 95), max(L), "| rings", round(float(np.mean(n)), 1), "| length of all lines, end over middle", np.round([min(m), np.median(m), max(m)], 2))
print("4. taiji of one ring all of the same hand along it?", {g: round(float(np.mean([abs(h) / max(1, round(a * 24)) for o in G(d, g) for r in o["rings"] for h, a, l in zip(r["hand"], r["ok"], r["L"]) if a > 0 and l >= 60])), 2) for d, g in W if G(d, g)})
print("5. the long life in the check run:", [(k, r["t0"], len(r["L"]), r["L"][0], r["L"][-1], float(np.median(r["round"])), hold(r)) for k, o in D["check"].items() for r in o["rings"] if len(r["L"]) >= 100])
print("6. closed lines of any shape that keep their length within a factor 1.25 for >= 100: (box, from, how long, length, taiji share, roundness, end)")
for d in ("evidence", "check", "edge"):
    for k, o in D[d].items():
        for r in o["rings"]:
            L, b = r["L"], (0, 0)
            for i in range(len(L)):
                if len(L) - i <= b[0]: break
                j = i; lo = hi = L[i]
                while j < len(L) and max(hi, L[j]) <= 1.25 * min(lo, L[j]): lo, hi = min(lo, L[j]), max(hi, L[j]); j += 1
                b = max(b, (j - i, i))
            if b[0] >= 100: s = slice(b[1], b[1] + b[0]); print("  ", d, k, r["t0"] + b[1], b[0], round(float(np.median(L[s]))), round(float(np.mean(r["ok"][s])), 2), round(float(np.median(r["round"][s])), 2), r["end"], L[s][::25])
S = json.loads((H / "stay.json").read_text()); a = D["edge"]["edge10-227403"]["total"]; b = json.loads((H / "stay" / "go-227403.json").read_text())
print("7. the longer run repeats the first:", a == b["total"][:len(a)], "| the box after the line came apart: length of all lines, rings, lines round the box, every 100:", [t[1:] for t in b["total"][::100]])
print("8. how long would a plain ROUND ring of that length keep its length within 1.25 (R^2/2 falls by 1.17 per unit, doubt 2, edge10)? (box, held, round ring of that length)"); print("  ", [(k, v["time"], round((1.25 * (v["length"] / 1.118) * .75 / 2 / np.pi) ** 2 / 2 * (1 - .64) / 1.17)) for k, v in S.items() if v])
