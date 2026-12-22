"""Count tori in saved frames and follow each one. torus = a piece with exactly one hole, no cavity, not running through the box.
Knows nothing of the law. Input: uint8 frames (200 = 1.0); mask = value > thr."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "20261222-filled-rings"))
import shape  # noqa: E402


def wraps(m):
    """does the piece m run through the periodic box? (it does if it stays joined to its own copy in a doubled box)"""
    from scipy import ndimage
    s3 = np.ones((3, 3, 3))
    for ax in range(3):                       # quick exit: a free plane on every axis
        if m.any(tuple(i for i in range(3) if i != ax)).all():
            break
    else:
        return False
    lab, k = ndimage.label(np.tile(m, (3, 3, 3)), s3); n = m.shape[0]
    p = np.argwhere(m)[0]; c = p + n; a = lab[tuple(c)]
    return any(lab[tuple(p + np.array(d) * n)] == a for d in np.ndindex(3, 3, 3) if d != (1, 1, 1))


def frame(f, thr=100, least=30, most=60):
    """-> number of pieces, list of tori (cells, mask). If more than `most` pieces: only counted (a crowd, not followed)"""
    lab = shape.pieces(f > thr); ids, cnt = np.unique(lab[lab > 0], return_counts=True); big = ids[cnt >= least]
    if len(big) > most or (f > thr).mean() > .5:
        return len(big), None
    out = []
    for v in big:
        m = lab == v
        if shape.euler(m) == 0 and not wraps(m):
            inv = shape.pieces(~m)
            if len(np.unique(inv[inv > 0])) == 1:
                out.append(m)
    return len(big), out


def follow(F, every, thr=100, least=30):
    """tracks: list of dict(t0, t1, cells=[...]); two tori in successive frames are the same one if they share cells after
    letting the older one grow by one cell; the largest overlap wins"""
    from scipy import ndimage
    live, done, pieces, count = [], [], [], []
    for t, f in enumerate(F):
        n, T = frame(f, thr, least); pieces.append(n); count.append(-1 if T is None else len(T)); T = T or []; used = set(); nxt = []
        for tr in live:
            g = tr["mask"]
            for ax in range(3): g = g | np.roll(g, 1, ax) | np.roll(g, -1, ax)
            o = [(int((g & m).sum()), i) for i, m in enumerate(T) if i not in used]
            if o and max(o)[0] > 0:
                i = max(o)[1]; used.add(i); tr["mask"] = T[i]; tr["cells"].append(int(T[i].sum())); tr["t1"] = t * every; tr["gap"] = 0; nxt.append(tr)
            elif tr["gap"] < 1: tr["gap"] += 1; nxt.append(tr)            # one missed frame is allowed
            else: done.append(tr)
        for i, m in enumerate(T):
            if i not in used: nxt.append(dict(t0=t * every, t1=t * every, cells=[int(m.sum())], mask=m, gap=0))
        live = nxt
    done += live
    for d in done: d["last"] = np.argwhere(d.pop("mask")).mean(0).round(1).tolist(); d.pop("gap"); d["life"] = d["t1"] - d["t0"]
    return dict(pieces=pieces, tori=count, tracks=sorted(done, key=lambda d: -d["life"]))


if __name__ == "__main__":
    x = np.stack(np.meshgrid(*[np.arange(40)] * 3, indexing="ij")) - 19.6; r = np.hypot(x[0], x[1])
    tor = lambda s=0, a=3: np.roll(200 * (np.hypot(r - 10, x[2]) < a), (s, s, s), (0, 1, 2)).astype("u1")
    ok = lambda b, t: print("PASS" if b else "FAIL", t)
    ok(frame(tor())[0] == 1 and len(frame(tor())[1]) == 1, "a torus is one torus"); ok(len(frame(tor(20))[1]) == 1, "a torus over the seam")
    ok(not frame(200 * (r < 4).astype("u1"))[1], "a rod through the box is not a torus"); ok(not frame(200 * ((x ** 2).sum(0) < 60).astype("u1"))[1], "a ball is not a torus")
    ok(not frame(200 * ((abs(x[0]) < 2) & (abs(x[1] - x[2]) < 3)).astype("u1"))[1], "a slanted rod through the box is not a torus")
    q = follow([tor(i) for i in range(6)] + [0 * tor()] * 3, 5); ok(len(q["tracks"]) == 1 and q["tracks"][0]["life"] == 25, "a moving torus is followed, then gone")
