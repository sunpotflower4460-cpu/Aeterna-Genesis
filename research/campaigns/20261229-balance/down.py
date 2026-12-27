"""down.py : rings that come DOWN to a size (they were at least 1.3 x as long before) against rings that come UP to it (never longer than 1.1 x). At a size to settle at, the ones coming down must stop."""
import json, sys
import numpy as np
from pathlib import Path
from rate import W, LOW
def looks(o):
    h = o["params"]["h"]; f = lambda l: (l * h / 2 / np.pi) ** 2 / 2; e = o["params"]["every"]; w = round(W / e); out = []
    for r in o["rings"]:
        L, q = r["L"], r.get("round") or []
        for i in range(0, len(q), w):
            if q[i] < .7: continue
            k = "down" if max(L[:i + 1]) >= 1.3 * L[i] else "up" if max(L[:i + 1]) <= 1.1 * L[i] and i >= w else None
            if k is None: continue
            if i + w < len(L): out.append((k, L[i], (f(L[i + w]) - f(L[i])) / W))
            elif r["end"] == "shrank away": out.append((k, L[i], (f(LOW) - f(L[i])) / ((len(L) - i) * e)))
    return out
if __name__ == "__main__":
    P = Path(__file__).resolve().parent.parent / "20261228-taiji-ring"
    for n, F in (("calm", P.glob("evidence/calm*")), ("edge10", [*P.glob("edge/edge10*"), *P.glob("stay/new*"), *P.glob("stay/big*")]), ("edge11", P.glob("edge/edge11*")), ("storm", P.glob("evidence/storm*"))):
        X = [x for f in F for x in looks(json.loads(f.read_text()))]
        for k in ("down", "up"): print(n, k, [(f"{a}-{b}", len(v), round(float(np.mean(v)), 2), round(float(np.std(v) / len(v) ** .5), 2)) for a, b in ((20, 24), (24, 30), (30, 38), (38, 48), (48, 65), (65, 95), (95, 150)) if len(v := [x[2] for x in X if x[0] == k and a <= x[1] < b]) > 5])
