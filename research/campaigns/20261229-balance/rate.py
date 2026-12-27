"""rate.py : do rings of one size grow, and of another shrink? Rings born from white (records of ring.py), untouched.
 A LOOK = a ring that is round now (>= .7) with length L0 now; looks of one ring are W = 5 time units apart. rate = change of R^2/2 per time unit over the next W (R = length / 2 pi, units of the law).
 The size is taken at the START and a ring that shrinks away within W is counted, with its change down to the smallest ring read (18 cells), so that the lost ones are not forgotten. A ring that meets another or comes apart within W is left out and counted (cut).
 BALANCE at size L*: below it the mean rate is > 0, above it < 0 (a size to settle at). The other way round is a watershed: nothing settles there."""
import json
import numpy as np
from pathlib import Path
W, BINS = 5, (24, 30, 38, 48, 60, 75, 95, 130, 200); LOW = 18
def windows(o, W=W):
    """(length at the start, rate or None if cut, taiji share at the start, ring)"""
    out = []; h = o["params"]["h"]; f = lambda l: (l * h / 2 / np.pi) ** 2 / 2; every = o["params"]["every"]; w = round(W / every)
    for j, r in enumerate(o["rings"]):
        L, q = r["L"], r.get("round") or []
        for i in range(0, len(q), w):
            if q[i] < .7: continue
            if i + w < len(L): d = (f(L[i + w]) - f(L[i])) / W
            elif r["end"] == "shrank away": d = (f(LOW) - f(L[i])) / ((len(L) - i) * every)
            elif r["end"] == "still there": continue
            else: d = None
            out.append((L[i], d, r["ok"][i], j))
    return out
def table(files, g=np.random.default_rng(0)):
    """per size: looks, share cut, boxes, mean rate, 5-95 % (boxes drawn again)"""
    B = [windows(json.loads(Path(f).read_text())) for f in files]; T = []
    for a, b in zip(BINS, BINS[1:]):
        Z = [w for v in B for w in v if a <= w[0] < b]; X = [[w[1] for w in v if a <= w[0] < b and w[1] is not None] for v in B]; X = [x for x in X if x]; n = sum(map(len, X)); cut = round(1 - n / len(Z), 2) if Z else 0
        if n < 10 or len(X) < 3: T.append((a, b, n, cut, len(X), None, None, None)); continue
        d = [np.mean(np.concatenate([X[i] for i in g.integers(len(X), size=len(X))])) for _ in range(500)]; T.append((a, b, n, cut, len(X), *(round(float(v), 2) for v in (np.mean(np.concatenate(X)), *np.percentile(d, (5, 95))))))
    return T
if __name__ == "__main__":
    P = Path(__file__).resolve().parent.parent / "20261228-taiji-ring"
    for n, F in (("calm b0 c.8", P.glob("evidence/calm*")), ("edge b.5 c-1.0", [*P.glob("edge/edge10*"), *P.glob("stay/new*"), *P.glob("stay/big*")]), ("edge b.5 c-1.1", P.glob("edge/edge11*")), ("storm b.5 c-1.2", P.glob("evidence/storm*")), ("wild b0 c-2.5", P.glob("evidence/wild*")), ("long b3 c-.2", P.glob("evidence/long*"))):
        print(n); [print("   %3d-%3d  looks %4d cut %.2f boxes %2d  rate %s  (%s .. %s)" % t) for t in table(sorted(F))]
