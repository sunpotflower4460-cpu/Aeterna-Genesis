"""Initial fields and readers for the wind-fed superfluid study (see solver.c for the law)."""
import numpy as np


def pair(shape, b, noise, seed, bend=0.0):
    """Two straight antiparallel vortex lines along x, distance b apart in y (PLACED), plus complex noise.
    They carry each other along +z. bend: random displacement of each line (rms, long waves only)."""
    nx, ny, nz = shape
    rng = np.random.default_rng(seed)
    x = np.arange(nx)
    y, z = np.meshgrid(np.arange(ny) + 0.0, np.arange(nz) + 0.0, indexing="ij")
    psi = np.empty(shape, complex)
    d = np.zeros((4, nx))
    for m in range(1, 7):
        a, c = rng.normal(size=(2, 4, 1))
        d += a * np.cos(2 * np.pi * m * x / nx) + c * np.sin(2 * np.pi * m * x / nx)
    d *= bend / np.sqrt(6)
    for i in range(nx):
        y1, z1 = ny / 2 - b / 2 + .25 + d[0, i], nz / 4 + .25 + d[1, i]
        y2, z2 = ny / 2 + b / 2 + .25 + d[2, i], nz / 4 + .25 + d[3, i]
        ph = np.zeros((ny, nz))
        for m in range(-4, 5):
            for yy, zz, s in ((y1, z1, 1), (y2, z2, -1)):
                ph += s * np.angle(np.sin(np.pi * ((y - yy) + 1j * (z - zz + m * nz)) / ny))
        # remove the constant phase step across the z period (left over by the image sum)
        ph -= 2 * np.pi * (y2 - y1) / ny * z / nz
        # the y1-y2 dipole direction fixes which way they travel
        f = np.ones((ny, nz))
        for yy, zz in ((y1, z1), (y2, z2)):
            dy = (y - yy + ny / 2) % ny - ny / 2
            dz = (z - zz + nz / 2) % nz - nz / 2
            r = np.hypot(dy, dz)
            f = f * r / np.sqrt(r * r + 2)
        psi[i] = f * np.exp(1j * ph)
    return psi + noise * (rng.normal(size=shape) + 1j * rng.normal(size=shape)) / np.sqrt(2)


def white(shape, noise, seed):
    rng = np.random.default_rng(seed)
    return noise * (rng.normal(size=shape) + 1j * rng.normal(size=shape)) / np.sqrt(2)


def read_lines(path):
    raw = open(path, "rb").read()
    o, out = 0, []
    while o < len(raw):
        t = np.frombuffer(raw, "f4", 1, o)[0]
        nl, amb = np.frombuffer(raw, "i4", 2, o + 4)
        o += 12
        ls = []
        for _ in range(nl):
            n, closed, *wr = np.frombuffer(raw, "i4", 5, o)
            o += 20
            ls.append((np.frombuffer(raw, "f4", 3 * n, o).reshape(n, 3), int(closed), tuple(int(w) for w in wr)))
            o += 12 * n
        out.append((float(t), int(amb), ls))
    return out


def smooth_length(p, closed=True, k=5):
    """Length of the lattice curve after a k-point running mean (lattice staircase overcounts)."""
    if len(p) < 2 * k:
        return 0.0
    q = np.concatenate([p, p[:k] ]) if closed else p
    q = np.stack([np.convolve(q[:, a], np.ones(k) / k, "valid") for a in range(3)], 1)
    return float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())
