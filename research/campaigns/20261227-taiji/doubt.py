"""doubt.py FIELDS : after the fact, not registered. FIELDS = the films kept by SAVE (a quarter of the cuts)
1 eyes: ruler.py cannot see a drawn taiji WITH eyes, so T4 could hardly fail. Here small islands (up to 6 % of the disc) are painted over first, then the ruler is used, then the eyes are looked for in the unpainted cut."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import turn
from ruler import scan, drawn, surrogate
H = Path(__file__).resolve().parent
def paint(s, most):
    s = s.copy()
    for v in (True, False):
        L, k = nd.label(np.tile((s > 0) == v, (3, 3))); n = s.shape[0]; z = np.bincount(L.ravel()); s[(z[L] <= most)[n:2 * n, n:2 * n] & ((s > 0) == v)] *= -1
    return s
def eyed(f, lone=False):
    s = np.where(f > 0, 1., -1.); a = b = 0
    for R in (8, 10, 13, 16):
        for q in scan(paint(s, .06 * np.pi * R * R), (R,)):
            if q[0] == "taiji": a += 1; b += turn.eyes(s, q[1], q[2], R)
    return a, b
def film(p):
    z = np.load(p); g = np.random.default_rng(3); o = np.zeros((2, 2), int)
    for k in z.files:
        if k == "t": continue
        F = z[k].astype(float)
        for f in F[:: max(1, len(F) // 12)]: o += [eyed(f), eyed(surrogate(f, g))]
    return p.stem, o.tolist()
if __name__ == "__main__":
    print("1. test, taiji found / of them with eyes: drawn with eyes", eyed(drawn(eyes=True)), "drawn without", eyed(drawn())); S = {}
    with ProcessPoolExecutor(4) as ex:
        for k, o in ex.map(film, [p for p in sorted(Path(sys.argv[1]).glob("*.npz")) if (H / "evidence" / f"{p.stem}.json").exists()]): S.setdefault(k.rsplit("-", 1)[0], []).append(o)
    for g, o in S.items(): o = np.array(o); print("  ", g, "real: taiji", o[:, 0, 0].sum(), "with eyes", o[:, 0, 1].sum(), "| chance:", o[:, 1, 0].sum(), o[:, 1, 1].sum(), "| boxes with eyes", (o[:, 0, 1] > 0).sum(), "of", len(o))
    D = {f.stem: json.loads(f.read_text()) for f in sorted((H / "evidence").glob("*.json"))}
    print("2. does the way of wrapping fix the way of turning? (hand, sign of turn): count")
    for g in ("beat", "flat"): X = [(x["hand"], x["turned"] > 0) for k, r in D.items() if k.startswith(g + "-") for q in r["real"] for x in q["going"]]; print("  ", g, {str(k): X.count(k) for k in sorted(set(X))})
    print("3. how fast (degrees per unit of time; the beat of the law is c = .8 = 45.8)"); 
    for g in ("beat", "flat"): X = [abs(x["turned"]) / ((x["last"] - x["first"]) * .8) for k, r in D.items() if k.startswith(g + "-") for q in r["real"] for x in q["going"]]; print("  ", g, np.percentile(X, (5, 50, 95)).round(1))
    print("4. the two of chance that count:", [(k, x["turned"], x["R"]) for k, r in D.items() for q in r["chance"] for x in q["going"]])
    print("5. asked harder: at least 3 full turns", {g: [sum(abs(x["turned"]) >= 1080 for q in r[w] for x in q["going"]) for w in ("real", "chance") for k, r in D.items() if k.startswith(g + "-")] for g in ("beat", "flat")})
