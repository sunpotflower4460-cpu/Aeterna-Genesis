"""wall.py : from the RECORDED soap only: the mean soap as a function of the distance r from the centre of a round body (bag: from the centre of its shut-in water; small ball: its own centre), then the law's own four equations for X, Y, A, B along r with that soap held still.
Which beat does such a wall make by itself? scale > 1: the same wall, thickness kept, put further out (a bigger bag). Nothing fitted."""
import sys, numpy as np
from pathlib import Path
from bag import split, shut, th, LAW, own
def profile(u, m, hollow, h=.6):
    """u over r (cells of the last mean film): median in thin shells, smoothed; r in length units"""
    z = shut(m) if hollow else m; n = u.shape[0]; c = np.angle(np.exp(2j * np.pi * np.argwhere(z) / n).mean(0)) * n / 2 / np.pi % n; g = np.indices(u.shape) - c[:, None, None, None]; g = (g + n / 2) % n - n / 2
    return np.sqrt((g ** 2).sum(0)) * h, c
def normal(u, m, hollow, h=.6):
    """u against the signed distance from the middle of the wall. Middle of the wall at direction d = u-weighted mean radius of the wall along that direction (32x64 directions, u read by linear interpolation)"""
    from scipy.ndimage import map_coordinates as mc
    r, c = profile(u, m, hollow, h); s = np.arange(0, 14, .1); k = 400; i = np.arange(k) + .5; ph = np.arccos(1 - 2 * i / k); la = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.sin(ph) * np.cos(la), np.sin(ph) * np.sin(la), np.cos(ph)], 1); P = c[:, None, None] + (D.T[:, :, None] * s) / h; V = mc(u.astype(float), P, order=3, mode="grid-wrap"); M = mc(m.astype(float), P, order=1, mode="grid-wrap") > .5
    if not hollow: return s, V.mean(0), 0.
    w = np.maximum(V + .5, 0) * M; mid = (w * s).sum(1) / w.sum(1); x = np.arange(-6, 6, .1); return x, np.median([np.interp(x + a, s, v) for a, v in zip(mid, V)], 0), float(mid.mean())
def beat(x, u, R, P, T=1400, dr=.1, far=6., dt=.02):
    """shells around the centre; R = radius of the wall's middle (None: x is already the radius)"""
    r = np.arange(dr / 2, (R or 3) + far, dr); U = np.interp(r - (R or 0), x, u, left=u[0], right=u[-1]); e = np.arange(0, len(r) + 1) * dr; S = e ** 2; Vv = (e[1:] ** 3 - e[:-1] ** 3) / 3; t = th(U); q = np.maximum(1 - t, 0); dU = np.diff(U) / dr; D, Dy, DF, tau, chi, a, B0, rr = (float(P[k]) for k in ("D", "Dy", "DF", "tau", "chi", "a", "B", "r"))
    def lap(C, D, drift=None):
        F = np.zeros(len(r) + 1); F[1:-1] = D * np.diff(C) / dr
        if drift is not None: F[1:-1] -= D * drift * (C[1:] + C[:-1]) / 2 * dU
        return np.diff(F * S) / Vv
    X, Y, A, B = np.full(len(r), a), np.full(len(r), B0), np.full(len(r), a), np.full(len(r), B0); X = X * 1.02; w = t * Vv * (U > 0); w /= w.sum(); o = []
    dt = min(dt, .2 * dr * dr / DF)
    for i in range(round(T / dt)):
        if i % round(4 / dt) == 0: o.append((X * w).sum())
        z = tau * t; v = X * X * Y; X, Y, A, B = X + dt * (z * (A - B * X + v - X) + lap(X, D, chi)), Y + dt * (z * (B * X - v) + lap(Y, Dy)), A + dt * (-z * A + rr * q * (a - A) + lap(A, DF)), B + dt * (-z * B * X + rr * q * (B0 - B) + lap(B, DF))
    s = own.rises(o[100:], 400); return float(np.mean(np.diff(s)[-5:]))
if __name__ == "__main__":
    import json
    H = Path(__file__).resolve().parent
    for f in sorted((H / sys.argv[1]).glob("*.npz")):
        Z = np.load(f); r = json.loads(f.with_suffix(".json").read_text()); P = r["params"]; m = Z["soap"][-1] > 100; l = split(m); c = np.bincount(l[l > 0]); g = l == c.argmax()
        u = Z["u"].astype(float); sp = np.diff(r["big"]["rises"])[-5:].mean()
        if shut(g).sum() > 50: x, v, R = normal(u, g, True); print(f.stem, "bag: middle radius %.2f, top soap %.2f, from the recorded wall alone: beat %.2f ; twice as big %.2f ; recorded %.2f" % (R, v.max(), beat(x, v, R, P), beat(x, v, 2 * R, P), sp), flush=True)
        ball = [i for i in np.unique(l[l > 0]) if 150 < c[i] < 400][:1]
        for i in ball:
            x, v, _ = normal(u, l == i, False); q = [b for b in r["bodies"] if b["kind"] == "ball" and b["cells"] and abs(b["cells"][-1] - c[i]) < 3 and b["beats"]]; print("    small ball %d cells: from its soap alone %.2f ; recorded" % (c[i], beat(x, v, None, P)), np.round([np.mean([z["spacing"] for z in b["beats"][-5:]]) for b in q], 2), flush=True)
