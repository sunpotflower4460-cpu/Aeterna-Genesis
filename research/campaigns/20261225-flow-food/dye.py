"""dye.py : LOOKING ONLY. How much of a ring's soap is still the soap it had when it was marked?
The dye rides on what the soap really does. Between two looks (dp = .2) the soap amount rho changes by the liquid's flow (known, divergence-free on the faces) and by seeping (a pure gradient in this law, so the change of rho fixes it exactly). Dye goes with those amounts, share c of the cell it comes from (van Leer).
TWO ASSUMPTIONS that are not in the law: Ds = how fast soap grains change places without any net movement; s = how much soap is dissolved in the liquid outside: rho = (1 + u)/2 + s (the law only knows u; without s the outside would be about 0 or slightly below).
Nothing here is given back to the calculation."""
import numpy as np
from scipy.fft import rfftn, irfftn
R = lambda q, k, ax: np.roll(q, k, ax)


class Dye:
    def __init__(self, n, h, cases, t0=100., mark=None, every=4.):
        self.n, self.h, self.cases, self.t0, self.mark, self.every = n, h, cases, t0, mark, every; q = 2 * np.pi * np.fft.fftfreq(n); g = np.meshgrid(q, q, 2 * np.pi * np.fft.rfftfreq(n), indexing="ij"); self.gf = [np.exp(1j * x) - 1 for x in g]; gg = sum(abs(x) ** 2 for x in self.gf); self.ig = np.where(gg > 0, 1 / np.where(gg > 0, gg, 1), 0); self.last = None; self.C = None; self.out = {}; self.sub = 1; self.low = 1.
    def __call__(self, now, u, vf, dp):
        if now < self.t0 - 1e-6: return
        if self.C is None: M = self.mark(u); self.M0 = M; self.first = u.copy(); self.C = np.array([[m.astype("f4") for m in M] for _ in self.cases]) if len(M) else np.zeros((len(self.cases), 0) + (self.n,) * 3, "f4"); self.nk = 0
        elif self.C.shape[1]: self.move(self.last[0], u, self.last[1], self.last[2])
        self.last = (u.copy(), vf, dp)
        if now >= self.t0 + self.nk * self.every - 1e-6: self.out[round(self.t0 + self.nk * self.every)] = (np.clip(200 * self.C, 0, 255) + .5).astype("u1"); self.nk += 1
    def move(self, u0, u1, vf, dp):
        c = dp / self.h; r0 = (1 + u0) / 2; r1 = (1 + u1) / 2; adv = []
        if vf is None: adv = [np.zeros_like(r0)] * 3
        else:
            for ax, w in enumerate(vf): d = R(r0, -1, ax) - r0; p = R(d, 1, ax) * d; s = np.where(p > 0, 2 * p / np.where(p > 0, R(d, 1, ax) + d, 1), 0); k = w * c; adv.append(np.where(k > 0, k * (r0 + .5 * (1 - k) * s), k * (R(r0, -1, ax) - .5 * (1 + k) * R(s, -1, ax))))
        rest = r1 - r0 + sum(F - R(F, 1, ax) for ax, F in enumerate(adv)); P = -rfftn(rest) * self.ig   # lap P = rest ; seep = -grad P
        seep = [-irfftn(P * q, r0.shape) for q in self.gf]; k = 0
        for i, (Ds, s) in enumerate(self.cases):
            F = [a + b + (vf[ax] * c * s if vf is not None else 0) for ax, (a, b) in enumerate(zip(adv, seep))]; a, b = np.maximum(r0 + s, 1e-3), np.maximum(r1 + s, 1e-3); self.low = min(self.low, float((r0 + s).min())); give = sum(np.maximum(f, 0) + np.maximum(-R(f, 1, ax), 0) for ax, f in enumerate(F)); m = max(1, int(np.ceil((give / np.minimum(a, b)).max() / .45))); m = min(m, 40); self.sub = max(self.sub, m); C = self.C[i]
            for q in range(m):
                x, y = a + (b - a) * q / m, a + (b - a) * (q + 1) / m; N = C * x
                for ax, f in enumerate(F):
                    f = f / m; d = R(C, -1, ax + 1) - C; p = R(d, 1, ax + 1) * d; sl = np.where(p > 0, 2 * p / np.where(p > 0, R(d, 1, ax + 1) + d, 1), 0); up = np.where(f > 0, C + .5 * (1 - f / x) * sl, R(C, -1, ax + 1) - .5 * (1 + f / R(x, -1, ax)) * R(sl, -1, ax + 1)); J = f * up
                    if Ds: xr = R(x, -1, ax); J = J - Ds * dp / m / self.h ** 2 * 2 * x * xr / (x + xr) * d
                    N -= J - R(J, 1, ax + 1)
                C = (N / y).astype("f4")
            self.C[i] = C
