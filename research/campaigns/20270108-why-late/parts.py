"""parts.py DIR : for every body kept to the end, what its soap and its inside look like (time-mean fields of the last 1200) next to its beat.
vol = cells (u > 0) ; pace = mean th(u) inside ; work = sum of th(u) over the body and its rim (its reacting amount, cells) ; thick = 2 vol / area, in cells (tube radius) ; around = length of the tube / 2 pi (ring radius) ; hole = around - thick
X, Y, A, B = th-weighted means (what the reactions feel)"""
import json, sys, importlib.util, numpy as np
from pathlib import Path
from scipy import ndimage as nd
H = Path(__file__).resolve().parent; C = H.parent
q = importlib.util.spec_from_file_location("own", C / "20270105-own-beat" / "own.py"); own = importlib.util.module_from_spec(q); q.loader.exec_module(own)
KEYS = ("vol", "work", "pace", "peak", "thick", "around", "hole", "edge", "X", "Y", "A", "B")
def label(m):
    """periodic pieces"""
    L, n = nd.label(m); p = list(range(n + 1))
    def f(a):
        while p[a] != a: a = p[a]
        return a
    for ax in range(3):
        a, b = np.take(L, 0, ax).ravel(), np.take(L, -1, ax).ravel(); w = (a > 0) & (b > 0)
        for i, j in set(zip(a[w], b[w])): p[f(i)] = f(j)
    return np.array([f(a) for a in range(n + 1)])[L]
def bodies(f):
    r = json.loads(Path(f).read_text()); Z = np.load(Path(f).with_suffix(".npz")); u, t = Z["u"].astype(float), Z["th"].astype(float); L = label(u > 0); near = nd.distance_transform_edt(np.tile(L, (1, 1, 1)) == 0, return_indices=True)
    pad = 8; P = np.pad(L, pad, mode="wrap"); d, ix = nd.distance_transform_edt(P == 0, return_indices=True); sl = (slice(pad, -pad),) * 3; own_ = P[tuple(ix)][sl]; d = d[sl]; g = np.sqrt(sum(((np.roll(u, -1, a) - np.roll(u, 1, a)) / 2) ** 2 for a in range(3))); out = []
    for x in r["tracks"]:
        if x["end"] != "kept" or not (b := own.body(x)): continue
        c = np.round(x["at"]).astype(int) % 48; best = None
        for k in np.unique(L[L > 0]):   # the piece whose size and place fit the followed body
            m = L == k; ce = np.angle(np.exp(2j * np.pi * np.argwhere(m) / 48).mean(0)) * 48 / 2 / np.pi % 48; e = np.sqrt((((ce - x["at"] + 24) % 48 - 24) ** 2).sum()) + abs(m.sum() / b["size"] - 1) * 10
            if best is None or e < best[0]: best = (e, m, k)
        e, m, k = best; z = (own_ == k) & (d <= 5); w = t * z; area = (g * (abs(u) < .6) * z).sum() / 1.2; V = float(m.sum()); s = lambda F: float((F * w).sum() / w.sum()); th_ = 2 * V / area; ar = V / (2 * np.pi ** 2 * th_ ** 2)
        out.append(dict(kind=b["kind"], spacing=b["spacing"], breath=b["breath"], fit=e, vol=V, work=float(w.sum()), pace=float(t[m].mean()), peak=float(np.quantile(u[m], .9)), thick=th_, around=ar, hole=ar - th_, edge=float((z & (abs(u) < .6)).sum() / area), **{n: s(Z[n].astype(float)) for n in "XYAB"}))
    return r["params"], out
if __name__ == "__main__":
    for f in sorted((H / sys.argv[1]).glob("*.json")):
        p, B = bodies(f); print("----", f.stem)
        for b in sorted(B, key=lambda b: (b["kind"], b["vol"])): print("  %s beat %.2f breath %.1f%% fit %.1f |" % (b["kind"], b["spacing"], 100 * b["breath"], b["fit"]), " ".join("%s %.4g" % (k, b[k]) for k in KEYS))
