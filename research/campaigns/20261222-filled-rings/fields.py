"""PLACED starts: one vortex ring in fluid 1, its core filled with a given amount of fluid 2, whose phase winds m times
along the ring (the twist)."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../20261222-vortex-lineage"))
import common, lineage  # noqa: E402,F401

G = 1.5


def ring(N, R, amount, m, noise=.02, seed=1, tilt=0., centre=None):
    c = np.array(centre if centre is not None else [N / 2 - .37] * 3)
    x = np.stack(np.meshgrid(*[np.arange(N) + 0.] * 3, indexing="ij"), -1) - c
    x -= N * np.round(x / N)
    a = np.deg2rad(tilt)
    e, f = np.array([np.sin(a), 0, np.cos(a)]), np.array([np.cos(a), 0, -np.sin(a)])
    g = np.cross(e, f)
    z, u, v = x @ e, x @ f, x @ g
    rho = np.hypot(u, v) - R
    d = np.hypot(rho, z)
    ph = np.arctan2(z, rho) - np.arctan2(z, rho + 2 * R)
    s = np.sqrt(amount / (2 * np.pi ** 2 * R)) if amount else 0           # filled tube radius for density 1
    q = np.sqrt(.5 * (1 - np.tanh((d - s) / 1.))) if amount else 0 * d
    p = np.sqrt(np.clip(1 - q ** 2, 0, 1)) * d / np.sqrt(d * d + 2) * np.exp(1j * ph)
    q = q * np.exp(1j * m * np.arctan2(v, u))
    if amount:
        q = q * np.sqrt(amount / (np.abs(q) ** 2).sum())
    return p + common.white((N,) * 3, noise, seed), q.astype(complex)


def drop(N, amount, noise=.02, seed=1, h=1., dim=3):
    """PLACED: one round drop of fluid 2 at rest in fluid 1. No vortex, no ring, no hole. amount in physical volume."""
    c = np.random.default_rng(seed + 999).uniform(0, 1, dim) + N * h / 2
    x = np.stack(np.meshgrid(*[np.arange(N) * h] * dim, indexing="ij"), -1) - c
    d = np.linalg.norm(x, axis=-1)
    r = (3 * amount / 4 / np.pi) ** (1 / 3) if dim == 3 else (amount / np.pi) ** .5
    q = np.sqrt(.5 * (1 - np.tanh(d - r)))
    p = np.sqrt(1 - q ** 2) + 0j
    q = q * np.sqrt(amount / ((q ** 2).sum() * h ** dim))
    sh = (N,) * 3 if dim == 3 else (1, N, N)
    return (p + common.white((N,) * dim, noise, seed)).reshape(sh), q.astype(complex).reshape(sh)
