"""read.py DIR : local stops and starts of the outgoing waves along the lines"""
import json, sys, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; HI, LO, N = .3, .12, 8     # sends / silent, held for 8 looks (40 time units)
def runs(m, n): e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])); return [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a >= n]
def tracks(V):
    V = V[np.lexsort((V[:, 1], V[:, 0]))]; return np.split(V, np.flatnonzero(np.diff(V[:, 0])) + 1)
def med(v, n=3): v = np.pad(v, n // 2, "edge"); return np.median(np.lib.stride_tricks.sliding_window_view(v, n), 1)
def events(T):
    """stop: b = first look after the last sending stretch at which out < HI, c = start of the silent stretch"""
    for v in T:
        if len(v) < 2 * N: continue
        w = med(v[:, 7]); hi, lo = runs(w >= HI, N), runs(w <= LO, N)
        for a, b in hi:
            z = [x for x in lo if x[0] >= b]; nx = [x for x in hi if x[0] >= b]
            if z and not (nx and nx[0][0] < z[0][0]): yield "stop", v, b, z[0][0]
        for a, b in lo:
            z = [x for x in hi if x[0] >= b]; nx = [x for x in lo if x[0] >= b]
            if z and not (nx and nx[0][0] < z[0][0]): yield "start", v, b, z[0][0]
if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True, linewidth=200)
    for f in sorted((H / sys.argv[1]).glob("*.npz")):
        V = np.load(f)["rows"]; T = tracks(V); E = list(events(T)); s = [x for x in E if x[0] == "stop"]; g = [x for x in E if x[0] == "start"]; print("==", f.stem, "tracks", len(T), "stops", len(s), "starts", len(g), "| share of the line that sends (out >= .3), silent (<= .12):", [(int(t), round(float(np.mean(V[V[:, 1] == t, 7] >= HI)), 2), round(float(np.mean(V[V[:, 1] == t, 7] <= LO)), 2)) for t in range(100, int(V[:, 1].max()) + 1, 150)])
        q = V[(V[:, 7] >= HI)]; print("   sending points: out %.2f beat %.2f wall %.0f beyond %.2f | silent: beat %.2f; negative out below -.12: %.3f" % (*np.median(q[:, [7, 9, 10, 11]], 0), np.median(V[abs(V[:, 7]) <= LO, 9]), np.mean(V[:, 7] < -.12)))
        if s:
            M = lambda i, k: np.array([v[b + k, i] if 0 <= b + k < len(v) else np.nan for _, v, b, c in s]); print("   stops at t", sorted(int(v[b, 1]) for _, v, b, c in s)[::max(1, len(s) // 12)], "looks to silence, median", np.median([c - b for *_, b, c in s])); K = range(-10, 9, 2); print("   look   ", list(K))
            for nm, i in (("out", 7), ("over", 8), ("beat", 9), ("wall", 10), ("beyond", 11), ("length", 3)): print("   %-7s" % nm, np.array([np.nanmedian(M(i, k)) for k in K]))
