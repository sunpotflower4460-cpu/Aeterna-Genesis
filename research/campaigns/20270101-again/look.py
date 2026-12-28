"""look.py STATE.npy : chance that a silent point begins to send again within 50 units, by its state now (mean over boxes in brackets: boxes above the box's own mean)"""
import sys, numpy as np
from state import COL
R = np.load(sys.argv[1]).astype(float); C = {k: i for i, k in enumerate(COL)}; S = R[R[:, 3] <= 1]; hit = S[:, 3] == 1; bx = S[:, 0]; print("silent looks", len(S), "begin again within 50: %.4f" % hit.mean(), "on rings", len(S[S[:, 8] == 1]), "%.4f" % hit[S[:, 8] == 1].mean())
def tab(k, b, m=np.ones(len(S), bool), nm=""):
    x = S[:, C[k]]; o = []
    for l, h in zip(b, b[1:]):
        q = m & (x >= l) & (x < h); r = [hit[q & (bx == z)].mean() > hit[m & (bx == z)].mean() for z in np.unique(bx) if (q & (bx == z)).sum() >= 50]; o.append("%g-%g: %.3f n%d [%d/%d]" % (l, h, hit[q].mean() if q.any() else np.nan, q.sum(), sum(r), len(r)))
    print("  %-14s" % (nm or k), "  ".join(o))
if __name__ == "__main__":
    inf = np.inf
    tab("along_send", [0, 14, 20, 28, 40, 60, 100, 1e6]); q = ~np.isfinite(S[:, C["along_send"]]); print("  no sending point on its line: %.4f n%d" % (hit[q].mean(), q.sum()))
    tab("other", [0, 14, 18, 22, 26, 32, 40, 91]); tab("dother_100", [-90, -10, -4, 0, 4, 10, 90]); tab("beat", [-1, -.02, -.01, -.005, 0, .005, .01, .02, 1]); tab("over", [0, .02, .05, .1, .15, .2, .3, 2]); tab("speed", [0, .02, .05, .1, .2, 9]); tab("ring", [-.5, .5, 1.5]); tab("length", [0, 60, 100, 160, 250, 400, 1e5]); tab("dlength_50", [0, .5, .8, .95, 1.05, 1.25, 2, 1e4]); tab("to_sender", [0, 14, 18, 22, 28, 40, 200]); tab("curv", [0, .01, .02, .03, .045, .06, 1]); tab("t", [150, 400, 700, 1000, 1400, 1900])
    a = S[:, C["along_send"]]; f = a > 28; print("only points with no sender within 28 along the line:"); 
    for k, b in (("other", [0, 14, 18, 22, 26, 32, 40, 91]), ("dother_100", [-90, -10, -4, 0, 4, 10, 90]), ("over", [0, .02, .05, .1, .15, .2, .3, 2]), ("beat", [-1, -.01, -.005, 0, .005, .01, .02, 1]), ("dlength_50", [0, .5, .8, .95, 1.05, 1.25, 2, 1e4]), ("curv", [0, .01, .02, .03, .045, .06, 1]), ("ring", [-.5, .5, 1.5]), ("speed", [0, .02, .05, .1, .2, 9])): tab(k, b, f)
