"""Is a one-hole piece a plain donut, or a branched tube that happens to have one loop?
Walk outwards from a cell of the piece and count the places where the walk ends. On a plain ring there is one end (the far side) wherever you start. A branch adds ends.
ends(mask, h_step): the largest number of ends over several starts. donut = one hole, no cavity, not through the box, ends == 1."""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "20261222-many-whites"))
import tori
shape = tori.shape; S3 = np.ones((3, 3, 3))


def whole(m):
    n = m.shape[0]; lab, _ = ndimage.label(np.tile(m, (3, 3, 3)), S3); c = np.bincount(lab.ravel()); c[0] = 0; k = int(np.flatnonzero(c == c.max())[0]); return np.pad(lab[ndimage.find_objects(lab, max_label=k)[k - 1]] == k, 1)


def ends(m, step=3, starts=8):
    w = whole(m); P = np.argwhere(w); best = 0; cross = ndimage.generate_binary_structure(3, 1); pick = P[np.linspace(0, len(P) - 1, starts).astype(int)]
    for p in pick:
        D = np.full(w.shape, -1); cur = np.zeros(w.shape, bool); cur[tuple(p)] = True; D[cur] = 0; seen = cur.copy(); d = 0
        while cur.any():
            d += 1; cur = ndimage.binary_dilation(cur, S3 if d % 2 else cross) & w & ~seen; seen |= cur; D[cur] = d
        lv = np.where(w, D // step, -1); e = 0
        for l in range(1, lv.max() + 1):
            lab, k = ndimage.label(lv == l, S3)
            if k:
                up = np.unique(lab[ndimage.binary_dilation(lv == l + 1, S3) & (lab > 0)]); size = np.bincount(lab.ravel(), minlength=k + 1); e += sum(j not in up and size[j] >= 8 for j in range(1, k + 1))
        best = max(best, e)
    return best


def donuts(f, thr=100, least=30):
    return [dict(cells=r["cells"], ends=ends(r["mask"])) for r in shape.report(f > thr, least) if r["handles"] == 1 and r["cavities"] == 0 and not tori.wraps(r["mask"])]


if __name__ == "__main__":
    n = 64; g = np.stack(np.meshgrid(*[np.arange(n) - 32.] * 3, indexing="ij")); rng = np.random.default_rng(0); ok = True
    for t in range(4):
        q = np.linalg.qr(rng.normal(size=(3, 3)))[0]; x, y, z = np.tensordot(q, g, 1); r = np.hypot(x, y)
        ring = (r - 13) ** 2 + z ** 2 < 4.5 ** 2; oval = (np.hypot(x / 1.5, y) - 10) ** 2 + (z - 2 * np.sin(2 * np.arctan2(y, x))) ** 2 < 3.6 ** 2; tail = ring | ((y ** 2 + z ** 2 < 4.5 ** 2) & (x > 13) & (x < 29)); two = tail | ((x ** 2 + z ** 2 < 4.5 ** 2) & (y > 13) & (y < 27))
        e = [ends(np.roll(m, (30, 5, 11), (0, 1, 2))) for m in (ring, oval, tail, two)]; good = e[0] == e[1] == 1 and e[2] > 1 and e[3] > 1; ok &= good; print("ring, oval wavy ring, ring+tail, ring+2 tails:", e, "ok" if good else "WRONG")
    print("PASS" if ok else "FAIL")
