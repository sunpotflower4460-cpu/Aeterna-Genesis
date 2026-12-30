"""balls.py : old records only, before any new box (looked at freely, not registered). Does a small round BALL also beat later when pushed? Balls under 850 cells, followed to the end."""
import json, sys, importlib.util, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parent
q = importlib.util.spec_from_file_location("own", C / "20270105-own-beat" / "own.py"); own = importlib.util.module_from_spec(q); q.loader.exec_module(own)
G = {}
for d, nm in (("20270107-slow-soap", "M .02"), ("20270106-no-beat", "M 1 (01-06)"), ("20270105-own-beat", "M 1 (01-05)")):
    for f in sorted((C / d / "evidence").glob("*.json")):
        if json.loads(f.read_text())["params"]["B"] != 1.9: continue
        p, B = own.box(f); G.setdefault(nm, {}).setdefault(p["seed"], {})[p["b"]] = B
m = lambda x: round(float(np.mean(x)), 2) if len(x) else None
for nm, Q in G.items():
    S = sorted({b for w in Q.values() for b in w})
    allb = [(x["size"], x["spacing"], b) for w in Q.values() for b, B in w.items() for x in B if x["kind"] == "ball" and x["size"] < 850]
    print("----", nm, "whites", len(Q), "pushes", S)
    for lo, hi in ((300, 380), (380, 440), (440, 600), (600, 850)): print("  balls of %d-%d cells:" % (lo, hi), {b: (m([y for s, y, c in allb if c == b and lo <= s < hi]), sum(c == b and lo <= s < hi for s, y, c in allb)) for b in S})
    ref = max(S)
    for kind in ("ball", "ring"):
        for b in S:
            if b == ref: continue
            D = []
            for s, w in sorted(Q.items()):
                P = [x["spacing"] - y["spacing"] for x in w.get(b, []) for y in w.get(ref, []) if x["kind"] == y["kind"] == kind and abs(x["size"] / y["size"] - 1) <= .05 and (kind == "ring" or x["size"] < 850)]; D.append(m(P))
            print("  %s of equal size (5 %%), push %g minus %g, white by white" % (kind, b, ref), D)
    r = [np.corrcoef([x["size"] for x in B], [x["spacing"] for x in B])[0, 1] for w in Q.values() for b, B in w.items() if b == ref and len(B) > 3]; print("  within a box: big bodies beat slower, corr", np.round(r, 2))
print("==== each ball box by box (size, spacing, breath %, mean X, lowest X, highest X)")
def det(f):
    r = json.loads(f.read_text()); out = []
    for x in r["tracks"]:
        if x["end"] == "kept" and (b := own.body(x)): X = np.array(x["X"]); out.append((b["kind"], round(b["size"]), round(b["spacing"], 2), round(100 * b["breath"], 1), round(X.mean(), 3), round(np.quantile(X, .02), 3), round(np.quantile(X, .98), 3)))
    return sorted(out, key=lambda q: (q[0], q[1]))
for d in ("20270107-slow-soap", "20270106-no-beat"):
    for f in sorted((C / d / "evidence").glob("*.json")):
        if f.stem.startswith(("push-", "push19", "nopush")): print(d[9:], f.stem, *["%s %d %.1f (%.1f%%) X %.3f %.3f-%.3f" % q for q in det(f)], sep=" | ")
