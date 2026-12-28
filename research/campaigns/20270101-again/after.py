"""after.py DIR : NOT registered, written after reading test.txt.
(1) how far along the line the nearest sender was, when it began and when the waves were back (4-8 cells of overlap in the measuring shell would make <= 16 cells trivial)
(2) starts without a sender within 20 cells: length jump (joined / cut) or not; was there a sender anywhere on that line
(3) beside a sender: how often it begins, by the sender's beat; rings only
(4) boxes: A1 and A3 on rings alone"""
import sys, numpy as np
from front import load
S, C = load(sys.argv[1]); p = lambda v: np.percentile(v, (10, 25, 50, 75, 90)).round(1)
print("(1) distance to the nearest sender along the line, when it begins", p(S[:, 4]), "when the waves are back", p(S[:, 3])); b = [0, 8, 12, 16, 20, 28, 60, np.inf]
for l, h in zip(b, b[1:]): print("   %g-%g: when back %d, when it begins %d, stay silent %d" % (l, h, *[((x > l) & (x <= h)).sum() for x in (S[:, 3], S[:, 4], C[:, 3])]))
print("   the last row again (search stops at 60): back %d begins %d stay %d" % tuple((~np.isfinite(x)).sum() for x in (S[:, 3], S[:, 4], C[:, 3])))
f = S[S[:, 3] > 20]; j = f[:, 11] > 1.25; print("(2) no sender within 20 when back:", len(f), "| length jumped", int(j.sum()), "| not", int((~j).sum()), "of which sender within 28", int((f[~j, 3] <= 28).sum()), "within 60", int((f[~j, 3] <= 60).sum()), "farther than 60 or none (see alone.py)", int((~np.isfinite(f[~j, 3])).sum()), "on rings", int(f[~j, 2].sum()))
a, c = S[S[:, 4] <= 20], C[C[:, 4] <= 20]; print("(3) beside a sender, share that begins, by the sender's beat against the free lines")
for l, h in ((-1, -.03), (-.03, -.015), (-.015, 0), (0, .015), (.015, 1)): u, v = [((x[:, 5] >= l) & (x[:, 5] < h)).sum() for x in (a, c)]; print("   %g..%g: begins %d stays %d share %.2f" % (l, h, u, v, u / max(u + v, 1)))
for nm, m in (("rings", 1), ("round the box", 0)): s, d = S[S[:, 2] == m], C[C[:, 2] == m]; a, c = s[s[:, 4] <= 20], d[d[:, 4] <= 20]; print("(4)", nm, "starts", len(s), "sender near when back %.2f stay %.2f" % ((s[:, 3] <= 20).mean(), (d[:, 3] <= 20).mean()), "| sender's beat begin %.4f stay %.4f" % (np.nanmedian(a[:, 5]), np.nanmedian(c[:, 5])))
