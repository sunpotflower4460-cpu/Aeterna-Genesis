"""test.py DIR [DIR ...] : the registered lines L1-L4, per law, one box = one vote.  Round = median roundness >= .6, all rings followed from t = 100"""
import sys, numpy as np
from lives import load
from math import comb
def fisher(a, n, b, m):   # one-sided: a of n at least this much above b of m
    N, K = n + m, a + b; return sum(comb(K, i) * comb(N - K, n - i) for i in range(a, min(n, K) + 1)) / comb(N, n)
if __name__ == "__main__":
    K = {}
    for d in sys.argv[1:]:
        for R, B in load(d):
            if B["box"] in ("A-228900", "A-228901"): continue   # the pilot boxes law11-1 and law11-2 again: not new, replaced by A-228920/921
            K.setdefault((B["b"], B["c"]), []).append((R, B))
    Z = {}
    for k, v in sorted(K.items()):
        n = len(v); good = [[r for r in R if r["round"] >= .6 and r["sends"] >= .5 and r["life"] >= 600] for R, _ in v]; r1 = [r for R, _ in v for r in R if r["round"] >= .6 and r["life"] >= 100]
        L1 = sum(map(bool, good)); L2 = sum(any(r["end"] == "still there" for r in g) for g in good); L3 = sum(any(r["end"] == "still there" and r["hold"] >= .9 for r in g) for g in good); fell = sum(r["fell"] for r in r1); Z[k] = (L1, n, fell, len(r1), L2)
        print("b %.2f c %.2f | boxes %d to T %.0f, still with a line at the end %d | L1 boxes with a long-lived sending round ring %d | L2 still there at the end %d | L3 and not shrinking over the last 300 %d | L4 round rings living >= 100: %d, fell silent %d | free %.2f, points send %.2f silent %.2f" % (*k, n, np.mean([B["T"] for _, B in v]), sum(B["T"] >= 1800 for _, B in v), L1, L2, L3, len(r1), fell, np.nanmean([B["free"] for _, B in v]), np.mean([B["sends"] for _, B in v]), np.mean([B["silent"] for _, B in v])))
        for g in good:
            for r in g: print("     ", r["box"], "t %.0f life %.0f length %.0f -> %.0f, last 300: x %.2f, round %.2f sends %.2f %s" % tuple(r[x] for x in ("t0", "life", "L0", "L1", "hold", "round", "sends", "end")))
        ends = [r["end"] for r in r1]; print("      ends of the round rings living >= 100:", {e: ends.count(e) for e in sorted(set(ends))})
    if (.5, -1.) in Z:
        for k in Z:
            if k != (.5, -1.): a, n, f, m, x = Z[k]; A, N, F, M, X = Z[.5, -1.]; print("b %.2f c %.2f against the base law: L1 %d/%d v %d/%d p %.3f | L2 %d/%d v %d/%d p %.4f | L4 fell silent %d/%d v %d/%d p %.4f" % (*k, a, n, A, N, fisher(a, n, A, N), x, n, X, N, fisher(x, n, X, N), f, m, F, M, 1 if not m else fisher(m - f, m, M - F, M)))
