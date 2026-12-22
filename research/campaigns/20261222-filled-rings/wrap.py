"""POST-HOC check, written after the first runs: a rod running right through the periodic box also has Euler number 0,
so shape.py alone would call it a torus. Unfold each piece across the glued faces; if a cell is reached at two different
places the piece wraps the box and is NOT a torus. Also gives the unfolded extent and the ring radius."""
import numpy as np
from collections import deque


def unfold(mask):
    """-> wraps (per axis), unfolded cell coordinates"""
    N = np.array(mask.shape)
    start = tuple(np.argwhere(mask)[0])
    pos = {start: start}
    todo, wraps = deque([start]), [False] * 3
    near = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]
    while todo:
        q = todo.popleft()
        p = pos[q]
        for d in near:
            u = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
            k = (u[0] % N[0], u[1] % N[1], u[2] % N[2])
            if not mask[k]:
                continue
            if k in pos:
                for a in range(3):
                    if pos[k][a] != u[a]:
                        wraps[a] = True
            else:
                pos[k] = u
                todo.append(k)
    return wraps, np.array(list(pos.values()))


if __name__ == "__main__":
    import sys, shape
    x = np.stack(np.meshgrid(*[np.arange(40)] * 3, indexing="ij")) - 19.6
    rod = np.hypot(x[0], x[1]) < 4
    tor = np.roll(np.hypot(np.hypot(x[0], x[1]) - 10, x[2]) < 3, (20, 20, 7), (0, 1, 2))
    r, t = shape.report(rod)[0], shape.report(tor)[0]
    print("PASS" if r["handles"] == t["handles"] == 1 and any(unfold(rod)[0]) and not any(unfold(tor)[0]) else "FAIL", "a rod through the box is told apart from a torus lying across the seam")
    if len(sys.argv) > 1:
        rho = np.load(sys.argv[1])["rho"].astype(float) / 200
        for i in range(20, len(rho), 3):
            out = []
            for p in shape.report(rho[i] > .3):
                if p["cells"] >= 60:
                    w, u = unfold(p["mask"])
                    out.append((p["cells"], "holes", p["handles"], "WRAPS" + "".join("xyz"[a] for a in range(3) if w[a]) if any(w) else "free", (np.ptp(u, 0) + 1).tolist()))
            print(4 * i, *out)
