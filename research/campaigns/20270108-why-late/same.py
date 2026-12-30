"""same.py DIR : which ONE thing, made equal, makes the delay go away?  One common slope for pushed and unpushed rings (beat against that thing), then what is left between them.
left = delay left over / delay at equal size; far = how far apart the groups are in that thing, in units of the spread inside a group (large = the slope is stretched)"""
import sys, numpy as np
from pathlib import Path
from parts import H, KEYS, bodies
def load(d): return [(f.stem.rsplit("-", 1)[1], p["b"], x) for f in sorted((H / d).glob("*.json")) for p, B in [bodies(f)] for x in B]
def left(R, k, b1, b0=-.002):
    """common slope over all rings with a separate level for every push"""
    y, q, g = (np.array(z) for z in ([x["spacing"] for _, _, x in R], [x[k] if k != "1/vol" else 1000 / x["vol"] for _, _, x in R], [b for _, b, _ in R])); c = lambda z: z - sum((g == b) * z[g == b].mean() for b in set(g)); s = (c(q) @ c(y)) / (c(q) @ c(q)); r = y - s * q
    return s, r[g == b1].mean() - r[g == b0].mean(), np.std(c(y) - s * c(q)), abs(q[g == b1].mean() - q[g == b0].mean()) / c(q).std(), r, g
if __name__ == "__main__":
    for kind in ("ring", "ball"):
        R = [z for z in load(sys.argv[1]) if z[2]["kind"] == kind and (kind == "ring" or z[2]["vol"] < 850)]; S = sorted({b for _, b, _ in R})[:-1]; print("====", kind, len(R)); base = {b: left(R, "1/vol", b)[1] for b in S}
        for k in ("1/vol",) + KEYS: v = [left(R, k, b) for b in S]; print("  %-7s slope %9.3f scatter %.3f |" % (k, v[0][0], v[0][2]), " ".join("push %g: delay %+.2f left %+.2f far %.1f;" % (b, z[1], z[1] / base[b], z[3]) for b, z in zip(S, v)))
