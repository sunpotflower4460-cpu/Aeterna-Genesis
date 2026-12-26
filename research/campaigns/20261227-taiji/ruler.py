"""ruler.py : is there a taiji (two halves that wrap round each other) in a flat cut of a field? Only the sign of the field is used.
For a centre and a radius R, on every ring r = .25 R ... R: a0 = mean of the sign, a1 = its first angular part. Two equal arcs, one of each sign: a0 = 0, |a1| = 2/pi = .637.
TAIJI = on every ring |a0| <= .25 and |a1| >= .5 (half and half, one arc each), and the direction of a1 turns ONE way from the inner to the outer ring by 45 to 180 degrees (the drawn taiji: S of two half circles, r = R cos: 75 degrees from .25 R to R; a straight cut: 0).
HALVES = the same with a turn below 20 degrees (a straight cut). Eyes: a spot of the other sign inside each half at the middle ring; told apart, because eyes lower a1."""
import numpy as np
from scipy.fft import rfft2, irfft2, fft2, ifft2
RR = (6, 8, 10, 13, 17); K = 7
def rings(R): return np.linspace(.25 * R, R, K)
_c = {}
def kernels(n, R):
    if (n, R) not in _c:
        o = []
        for r in rings(R):
            m = 64; t = np.arange(m) * 2 * np.pi / m; k = np.zeros((2, n, n), complex)
            for a in t:
                x, y = r * np.cos(a), r * np.sin(a); i, j = int(np.floor(x)), int(np.floor(y)); fx, fy = x - i, y - j
                for p, q, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): k[0, (i + p) % n, (j + q) % n] += w / m; k[1, (i + p) % n, (j + q) % n] += w / m * np.exp(-1j * a)
            o.append(np.stack([np.conj(fft2(np.conj(q))) for q in k]))
        _c[(n, R)] = np.array(o)
    return _c[(n, R)]
def scan(f, RR=RR):
    """-> list of (kind, x, y, R, turn in degrees, direction of the outer ring)"""
    n = f.shape[0]; s = np.where(f > 0, 1., -1.); F = fft2(s); found = []
    for R in RR:
        if 2 * R >= n: continue
        k = kernels(n, R); a = ifft2(F[None, None] * np.array(k), axes=(-2, -1)); a0, a1 = a[:, 0].real, a[:, 1]; ok = (abs(a0) <= .25).all(0) & (abs(a1) >= .5).all(0)
        if not ok.any(): continue
        d = np.degrees(np.angle(a1[1:] / a1[:-1])); T = d.sum(0); one = (d * np.sign(T) >= -6).all(0); q = abs(a1).min(0)
        for kind, m in (("taiji", ok & one & (abs(T) >= 45) & (abs(T) <= 180)), ("halves", ok & (abs(T) < 20))):
            for x, y in np.argwhere(m): found.append((float(q[x, y]), kind, int(x), int(y), R, float(-T[x, y]), float(np.degrees(np.angle(np.conj(a1[-1, x, y]))))))
    out = []; dist = lambda p, q: np.hypot(*(((p[i] - q[i] + n / 2) % n - n / 2) for i in (2, 3)))
    for c in sorted(found, key=lambda c: (-c[4], -c[0])):   # one per place and kind, the largest radius first
        if all(c[1] != o[1] or dist(c, o) > max(c[4], o[4]) for o in out): out.append(c)
    return [c[1:] for c in out]
def surrogate(f, g):
    """a field with the same spectrum and random phases (nothing but chance) """
    F = fft2(f); return ifft2(abs(F) * np.exp(1j * np.angle(fft2(g.normal(size=f.shape))))).real
def drawn(n=64, R=16, eyes=False, hand=1):
    x, y = np.meshgrid(np.arange(n) - n / 2, np.arange(n) - n / 2, indexing="ij"); y = y * hand; s = np.where(x > 0, 1., -1.); s = np.where(np.hypot(x, y - R / 2) < R / 2, 1., s); s = np.where(np.hypot(x, y + R / 2) < R / 2, -1., s)
    if eyes: s = np.where(np.hypot(x, y - R / 2) < R / 7, -1., s); s = np.where(np.hypot(x, y + R / 2) < R / 7, 1., s)
    return s
if __name__ == "__main__":
    at = lambda f, k: [c[1:] for c in scan(f) if c[0] == k and np.hypot(c[1] - 32, c[2] - 32) < 4]
    print("drawn taiji, both hands:", at(drawn(), "taiji"), at(drawn(hand=-1), "taiji")); print("with eyes:", at(drawn(eyes=True), "taiji")); x = np.arange(64) - 32.; print("straight cut: taiji", at(np.tile(x[:, None], 64), "taiji"), "halves", at(np.tile(x[:, None], 64), "halves")[:1])
    X, Y = np.meshgrid(x, x, indexing="ij"); r, t = np.hypot(X, Y), np.arctan2(Y, X); print("one-armed spiral cos(t - .15 r):", at(np.cos(t - .15 * r), "taiji")); print("spot:", at(8 - r, "taiji"), "stripes:", at(np.cos(.6 * x)[:, None] * np.ones(64), "taiji"))
