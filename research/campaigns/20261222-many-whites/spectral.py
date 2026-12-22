"""Whites that need long-range parts (solved with FFT), same start (uniform + tiny noise), left alone.
usage: spectral.py LAW out N h dt T every seed noise p...
oil     Cahn-Hilliard: two liquids that separate, amount conserved.          p: mean
soap    molecules that like to form thin tubes/walls (functionalised Cahn-Hilliard), amount conserved.  p: mean eta1 eta2 tilt
          F = int 1/2 (lap u - W'(u))^2 - eta1/2 |grad u|^2 - eta2 W(u),  W = 1/2 (u-1)^2 (u+1)^2 /2 + tilt (u - u^3/3)
active  liquid crystal whose molecules push the fluid (Stokes flow, no outside push).  p: a B C L activity lambda viscosity"""
import sys
import numpy as np
from scipy.fft import rfftn, irfftn


def main(law, out, n, h, dt, T, every, seed, am, *p):
    n, seed = int(n), int(seed); h, dt, T, every, am, *p = map(float, (h, dt, T, every, am, *p))
    rng = np.random.default_rng(seed); ax = (-3, -2, -1)
    ft, bt = lambda f: rfftn(f, axes=ax), lambda f: irfftn(f, (n,) * 3, axes=ax)
    k = np.stack(np.meshgrid(2 * np.pi * np.fft.fftfreq(n, h), 2 * np.pi * np.fft.fftfreq(n, h), 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij")); k2 = (k ** 2).sum(0)
    kd = np.where(np.abs(k) > np.pi / h * .999, 0, k)                      # odd derivatives: no Nyquist part
    dea = (np.abs(k) < np.pi / h * 2 / 3).all(0)
    fc, fe = open(out + ".core", "wb"), open(out + ".csv", "w"); fe.write("t,norm,x1,x2\n"); ns, ev = round(T / dt), round(every / dt)
    if law in ("oil", "soap"):
        u = am * rng.normal(size=(n,) * 3); u += p[0] - u.mean(); U = ft(u)
        for s in range(ns + 1):
            if s % ev == 0:
                if not np.isfinite(u).all(): sys.exit("nonfinite")
                fc.write(np.clip(100 * (u + 1), 0, 255).astype("u1").tobytes()); fc.flush(); fe.write(f"{s * dt:g},{(u * u).mean():.8g},{u.mean():.8g},{u.max():.8g}\n"); fe.flush()
            if law == "oil":                                               # u_t = lap(u^3 - u - lap u); linear splitting (stable)
                U = (U - dt * k2 * ft(u ** 3 - 3 * u)) / (1 + dt * k2 * (2 + k2))
            else:
                e1, e2, ti = p[1:]; W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u
                w = bt(-k2 * U) - W1; mu = bt(-k2 * ft(w)) - W2 * w + e1 * bt(-k2 * U) - e2 * W1
                A, B = 4., 6.                                              # constant-coefficient stabiliser
                S = k2 * (k2 * k2 + A * k2 + B); U = (U * (1 + dt * S) - dt * k2 * ft(mu)) / (1 + dt * S)
            u = bt(U)
    else:
        a, B, C, L, ze, la, eta = p; M = [[0, 1, 2], [1, 3, 4], [2, 4, 5]]; R = ((0, 0), (0, 1), (0, 2), (1, 1), (1, 2)); inv = np.where(k2 > 0, 1 / np.where(k2 > 0, k2, 1), 0)
        q = am * rng.normal(size=(5,) + (n,) * 3); Qk = ft(q); q0 = (B / 6 ** .5 + (B * B / 6 - 4 * a * C) ** .5) / 2 / C
        for s in range(ns + 1):
            f = np.concatenate([q, [-q[0] - q[3]]]); F = np.concatenate([Qk, [-Qk[0] - Qk[3]]]); t2 = sum(f[M[i][j]] ** 2 for i in range(3) for j in range(3))
            fo = np.stack([-ze * sum(1j * kd[j] * F[M[i][j]] for j in range(3)) for i in range(3)]); pr = sum(kd[i] * fo[i] for i in range(3)) * inv
            v = (fo - kd * pr) * inv / eta * dea; vel = bt(v)
            if s % ev == 0:
                if not np.isfinite(t2).all(): sys.exit("nonfinite")
                fc.write(np.clip(200 * (1 - t2 / q0 ** 2), 0, 255).astype("u1").tobytes()); fc.flush(); fe.write(f"{s * dt:g},{t2.mean():.8g},{(vel ** 2).sum(0).mean() ** .5:.8g},0\n"); fe.flush()
            G = bt(np.stack([1j * kd[j] * v[i] for i in range(3) for j in range(3)])).reshape(3, 3, n, n, n)      # G[i][j] = d_j v_i
            E, O = (G + G.swapaxes(0, 1)) / 2, (G - G.swapaxes(0, 1)) / 2
            QE = sum(f[M[i][j]] * E[i, j] for i in range(3) for j in range(3)); N = []
            for m, (i, j) in enumerate(R):
                d = float(i == j); QQ = sum(f[M[i][l]] * f[M[l][j]] for l in range(3))
                adv = sum(vel[l] * g for l, g in enumerate(bt(1j * kd * Qk[m])))
                S = sum(la * E[i, l] * (f[M[l][j]] + (l == j) / 3) + O[i, l] * (f[M[l][j]] + (l == j) / 3) + (f[M[i][l]] + (i == l) / 3) * (la * E[l, j] - O[l, j]) for l in range(3)) - 2 * la * (f[M[i][j]] + d / 3) * QE
                N.append(-adv + S - (a + C * t2) * f[m] + B * (QQ - d * t2 / 3))
            Qk = (Qk + dt * ft(np.stack(N)) * dea) / (1 + dt * L * k2); q = bt(Qk)


if __name__ == "__main__":
    main(*sys.argv[1:])
