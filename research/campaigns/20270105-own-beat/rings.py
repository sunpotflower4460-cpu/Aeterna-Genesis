"""rings.py : after the registered reading (not registered).  One line a ring, then: what goes with the spacing (own size, mates' size, breath, b), at the level of rings, of boxes, and inside boxes"""
import json, numpy as np
from own import H, box, rises
F = sorted((H / "evidence").glob("*.json")); T = []; r0 = json.loads(F[0].read_text()); print("keys", list(r0), "track keys", list(r0["tracks"][0]))
for f in F:
    p, B = box(f); K = [b for b in B]; tot = sum(b["size"] for b in K)
    for b in K:
        if b["kind"] == "ring": T.append((p["b"], p["seed"], b["size"], b["spacing"], b["breath"], b["dT"], b["dZ"] / b["size"], (tot - b["size"]) / max(len(K) - 1, 1), len(K), tot))
    R = [b for b in K if b["kind"] == "ring"]; print(f.stem, "bodies", len(K), "soap %.0f" % tot, "| rings size/spacing/breath/dT/dsize%:", "  ".join("%d/%.2f/%.3f/%+.2f/%+.1f" % (b["size"], b["spacing"], b["breath"], b["dT"], 100 * b["dZ"] / b["size"]) for b in R))
T = np.array(T); b, seed, z, s, w = T[:, :5].T; g = np.array([hash((x, y)) for x, y in zip(b, seed)])
def fit(cols, y): A = np.column_stack(cols + [np.ones(len(y))]); c = np.linalg.lstsq(A, y, rcond=None)[0]; return c, 1 - ((y - A @ c) ** 2).sum() / ((y - y.mean()) ** 2).sum()
def inner(v): return v - np.array([v[g == k].mean() for k in g])
n = len(z); print("rings", n)
for name, c in (("size", [z]), ("1/size", [1000 / z]), ("log size", [np.log(z)]), ("1/size + b", [1000 / z, b]), ("1/size + breath", [1000 / z, w]), ("b", [b]), ("breath", [w])): print("spacing ~", name, np.round(fit(c, s)[0], 3), "explains %.3f" % fit(c, s)[1])
print("inside boxes: spacing v own size corr %.2f, slope per 100 cells %.2f ; spread of spacing inside a box %.2f, between boxes %.2f" % (np.corrcoef(inner(z), inner(s))[0, 1], 100 * (inner(z) @ inner(s)) / (inner(z) @ inner(z)), inner(s).std(), (s - inner(s)).std()))
m = np.array([z[g == k].mean() for k in g]); print("own size and box mean size together", np.round(fit([z / 100, m / 100], s)[0], 3), "explains %.3f" % fit([z, m], s)[1])
c, _ = fit([1000 / z], s); e = s - fit([1000 / z], s)[0] @ np.array([1000 / z, np.ones(n)])
for x in sorted(set(b), reverse=True): print("b", x, "rings", (b == x).sum(), "size %.0f breath %.3f left over after 1/size %+.2f (box means %s)" % (z[b == x].mean(), w[b == x].mean(), e[b == x].mean(), np.round([e[(b == x) & (seed == q)].mean() for q in sorted(set(seed))], 2)))
dT, dZ = T[:, 5], T[:, 6]; print("inside boxes: drift of spacing v drift of size corr %.2f; all rings %.2f" % (np.corrcoef(inner(dT), inner(dZ))[0, 1], np.corrcoef(dT, dZ)[0, 1]))
