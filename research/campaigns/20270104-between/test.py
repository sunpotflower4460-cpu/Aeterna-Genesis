"""test.py BASE_DIR DIR : the registered lines K1-K3 per law; the base law .5/-1.0 is the control"""
import sys, warnings, numpy as np
from held import load, kept, held
from math import comb
def fisher(a, n, b, m): N, K = n + m, a + b; return sum(comb(K, i) * comb(N - K, n - i) for i in range(a, min(n, K) + 1)) / comb(N, n)
if __name__ == "__main__":
    K = load(sys.argv[1:]); A = sum(any(map(kept, R)) for _, R, _ in K[.5, -1.]); N = len(K[.5, -1.])
    for k, v in sorted(K.items()):
        n = len(v); a = sum(any(map(kept, R)) for _, R, _ in v); o = [r for _, R, _ in v for r in R if r["life"] >= 100]; f = sum(r["fell"] for r in o); g = [(y, i) for i, r in enumerate(r for _, R, _ in v for r in R) for y in r["grow"]]; u = sum(x for x, _ in g); m = len({i for _, i in g})
        K2 = "not decided" if len(o) < 10 else "rarely" if f <= .2 * len(o) else "often" if f >= .5 * len(o) else "sometimes"; K3 = "not decided" if len(g) < 40 or m < 8 else "grows at times" if u >= .25 * len(g) else "only shrinks" if u <= .1 * len(g) else "in between"
        print("b %.2f c %.2f boxes %d | K1 with a kept ring %d (%s), against the base law %d/%d p %.3f | K2 fell silent %d/%d %s | K3 growing %d/%d = %.2f from %d rings %s | THE PLACE: %s | held boxes %d" % (*k, n, a, "yes" if a >= .75 * n else "no" if a <= .4 * n else "sometimes", A, N, fisher(a, n, A, N), f, len(o), K2, u, len(g), u / max(len(g), 1), m, K3, "yes" if (K2, K3) == ("rarely", "grows at times") else "not decided" if "not decided" in (K2, K3) else "no", sum(any(map(held, R)) for _, R, _ in v)))
