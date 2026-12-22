"""Is a thing a torus? Holes of a region of the grid, counted, not judged by eye.
For a solid region the Euler number chi = pieces - handles + cavities: ball 1, solid torus 0, two handles -1."""
import numpy as np
from scipy import ndimage


def pieces(mask):
    """periodic connected pieces (sharing faces, edges or corners)"""
    lab, n = ndimage.label(mask, np.ones((3, 3, 3)))
    par = list(range(n + 1))

    def root(a):
        while par[a] != a:
            a = par[a]
        return a
    for ax in range(3):
        a, b = np.take(lab, 0, ax), np.take(lab, -1, ax)
        for d1 in (-1, 0, 1):
            for d2 in (-1, 0, 1):
                c = np.roll(b, (d1, d2), (0, 1))
                for u, v in {(int(x), int(y)) for x, y in zip(a[(a > 0) & (c > 0)], c[(a > 0) & (c > 0)])}:
                    par[root(u)] = root(v)
    m = np.array([root(a) for a in range(n + 1)])
    return m[lab]


def euler(mask):
    """Euler number of the union of closed unit cubes (periodic grid)"""
    def cells(axes):           # cells spanning `axes`; present if any adjacent cube is present
        m = mask
        for ax in range(3):
            if ax not in axes:
                m = m | np.roll(m, 1, ax)
        return int(m.sum())
    V, C = cells(()), cells((0, 1, 2))
    E = sum(cells((a,)) for a in range(3))
    F = sum(cells(a) for a in ((0, 1), (0, 2), (1, 2)))
    return V - E + F - C


def report(mask, least=20):
    lab = pieces(mask)
    out = []
    for v in np.unique(lab[lab > 0]):
        m = lab == v
        if m.sum() < least:
            continue
        inv = pieces(~m)
        cav = len(np.unique(inv[inv > 0])) - 1
        chi = euler(m)
        out.append(dict(cells=int(m.sum()), chi=chi, cavities=cav, handles=1 + cav - chi, where=[round(float(np.mean(x)), 1) for x in np.nonzero(m)], mask=m))
    return out


if __name__ == "__main__":
    x = np.stack(np.meshgrid(*[np.arange(40)] * 3, indexing="ij")) - 19.6
    rho = np.hypot(x[0], x[1])
    ball, tor = (x ** 2).sum(0) < 64, np.hypot(rho - 10, x[2]) < 3
    two = tor | (np.hypot(np.hypot(x[0], x[2]) - 10, x[1]) < 3)
    for n, m, h in (("ball", ball, 0), ("torus", tor, 1), ("torus over the seam", np.roll(tor, 20, 0), 1), ("shell", ball & ((x ** 2).sum(0) > 25), 0), ("two crossed tori", two, 3)):
        r = report(m)
        print("PASS" if len(r) == 1 and r[0]["handles"] == h else "FAIL", n, [(q["chi"], q["handles"], q["cavities"]) for q in r])
