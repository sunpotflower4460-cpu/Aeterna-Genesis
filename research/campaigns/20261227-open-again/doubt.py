"""doubt.py : after the fact, not registered"""
import json
import numpy as np
from read import H, BEAT, shuts, auc, cut
R = {f.stem: json.loads(f.read_text()) for f in sorted((H / "evidence").glob("*.json"))}; S = {g: [] for g in BEAT}
for k, r in R.items():
    g = k.rsplit("-", 1)[0]
    for s in shuts(r, BEAT[g]):
        c = r["follow"][s["ring"]]["soap"]; i = (s["t"] - r["params"]["T0"]) // 4; b = max(0, i - BEAT[g] // 8); s["before"] = c[b]; s["fall"] = c[i] / c[b] - 1; S[g].append(s)
K = {g: [s for s in v if s["out"]] for g, v in S.items()}; f = lambda L, q, o: [s[q] for s in L if s["out"] == o]
print("1. each white alone: sizes at the shut, opened | stayed shut ; AUC ; limit (errors, shuts)")
for g, L in K.items(): print("  ", g, sorted(f(L, "size", "open")), "|", sorted(f(L, "size", "shut")), auc(f(L, "size", "open"), f(L, "size", "shut")), cut(L))
print("2. O3 again by narrower size: 780-860 and 860-900, opened / all"); [print("  ", g, *(f'{sum(s["out"] == "open" for s in K[g] if a <= s["size"] < b)}/{sum(a <= s["size"] < b for s in K[g])}' for a, b in ((780, 860), (860, 900)))) for g in ("h3", "h35", "n4", "f4")]
print("3. limit when boxes are drawn again with return (5-95 %)"); g = np.random.default_rng(0)
for n, gs in (("ti .3", ("h3", "e3")), ("ti .35", ("h35",)), ("ti .4", ("n4", "f4"))):
    B = {}; [B.setdefault(s["box"], []).append(s) for q in gs for s in K[q]]; b = list(B); o = [cut([s for i in g.integers(len(b), size=len(b)) for s in B[b[i]]]) for _ in range(400)]; o = [x[0] for x in o if x]; print("  ", n, "boxes", len(b), np.percentile(o, (5, 50, 95)).round())
print("4. is it the size, or how fast it fell into the shut? AUC of size, of size 1/8 beat before, of the fall (h3, h35, n4)")
for q in ("h3", "h35", "n4"): print("  ", q, [None if (x := auc(f(K[q], w, "open"), f(K[q], w, "shut"))) is None else round(x, 2) for w in ("size", "before", "fall")])
print("5. how long the reopened shuts lasted:", {q: sorted(f(L, "n", "open")) for q, L in K.items()})
print("6. rings at T0 and what became of them: never shut / opened every time / ended shut or unknown")
for g in BEAT:
    n = a = b = c = 0
    for k, r in R.items():
        if k.rsplit("-", 1)[0] == g:
            for i, x in enumerate(r["follow"]): z = [s for s in S[g] if s["box"] == k and s["ring"] == i]; n += 1; a += not z; b += bool(z) and all(s["out"] == "open" for s in z); c += any(s["out"] != "open" for s in z)
    print("  ", g, n, a, b, c)
