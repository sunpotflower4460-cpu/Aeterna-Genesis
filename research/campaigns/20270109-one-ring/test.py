"""test.py [DIR] : the registered lines (PLAN.json). start = mean of the first 5 beats, end = mean of the last 5 beats of ONE ring.
expected change of the beat = -123.9 x change of A (slope between DIFFERENT rings of the slow-soap boxes of 20270108-why-late, fixed before)"""
import json, sys, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; SL = -123.9
def rings(d):
    out = []
    for f in sorted((H / d).glob("*.json")):
        r = json.loads(f.read_text()); big = max([b["cells"][-1] for b in r["bodies"] if b["kind"] == "ball" and b["cells"]], default=0)
        for i, b in enumerate(r["bodies"]):
            if b["kind"] == "ring" and len(b["beats"]) >= 12:
                g = {k: np.array([x[k] for x in b["beats"]]) for k in b["beats"][0]}; e = lambda k: float(g[k][-5:].mean() - g[k][:5].mean()); out.append(dict(seed=r["params"]["seed"], push=r["params"]["b"], box=f.stem, i=i, end=b["end"], big=big >= 3500, n=len(g["A"]), g=g, dA=e("A"), dall=e("all"), dalone=e("alone"), dT=e("spacing"), dV=e("cells") / g["cells"][:5].mean(), V=g["cells"][:5].mean()))
    return out
def half(y):
    """beat number at which half of the change is done (3-beat means, first crossing, straight between beats)"""
    y = np.convolve(y, np.ones(3) / 3, "valid"); a, b = y[:3].mean(), y[-3:].mean(); z = (y - a) / (b - a); i = int(np.argmax(z >= .5)); return float(i if i == 0 else i - 1 + (.5 - z[i - 1]) / (z[i] - z[i - 1])) + 1
if __name__ == "__main__":
    R = rings(sys.argv[1] if len(sys.argv) > 1 else "evidence"); C = [r for r in R if abs(r["dA"]) >= .003]; S = [r for r in R if abs(r["dA"]) < .001]
    for r in R: print(r["box"], "ring", r["i"], "beats", r["n"], r["end"], "size %.0f %+.1f %%" % (r["V"], 100 * r["dV"]), "A %+.4f (alone %+.4f)" % (r["dA"], r["dalone"]), "beat %+.2f expected %+.2f" % (r["dT"], SL * r["dA"]), "CHANGING" if r in C else "steady" if r in S else "-", "big ball" if r["big"] else "")
    W = sorted({r["seed"] for r in C}); q = {w: float(np.mean([r["dT"] for r in C if r["seed"] == w]) / np.mean([SL * r["dA"] for r in C if r["seed"] == w])) for w in W}; m = np.median(list(q.values())) if q else np.nan; n = sum(.5 <= v <= 1.5 for v in q.values())
    print("F1 MAIN changing rings", len(C), "whites", len(W), "beat change / expected:", {w: round(v, 2) for w, v in q.items()}, "median %.2f" % m, "->", "not decided (too few whites)" if len(W) < 5 else "ONE RING'S BEAT FOLLOWS ITS FOOD" if n >= len(W) - 1 and .7 <= m <= 1.3 else "IT DOES NOT" if m < .3 or m > 2 else "partly / not decided")
    s = [abs(r["dT"]) for r in S]; W2 = {r["seed"] for r in S}; print("F2 steady rings", len(S), "whites", len(W2), "|beat change| median %.2f, up to .3 in %d" % (np.median(s) if s else np.nan, sum(x <= .3 for x in s)), "->", "holds" if len(S) >= 8 and len(W2) >= 3 and np.mean(np.array(s) <= .3) >= .9 and np.median(s) <= .15 else "does not hold / too few")
    a = [r["dalone"] / r["dall"] for r in C]; print("F3 change of A with the ring alone / with everybody: ", np.round(a, 2), "->", "own soap" if a and min(a) >= .9 and max(a) <= 1.1 else "not only")
    h = [(half(r["g"]["cells"]), half(r["g"]["A"]), half(r["g"]["spacing"])) for r in C]; d = np.array([z - y for _, y, z in h]); e = np.array([y - x for x, y, _ in h])
    if h: print("F4 half-way beat (size, A, beat):", [tuple(round(v, 1) for v in z) for z in h], "\n   beat minus A median %+.1f, A minus size %+.1f" % (np.median(d), np.median(e)), "->", "together, order not readable" if abs(np.median(d)) < 1 else "food first" if np.median(d) >= 1 else "BEAT FIRST")
