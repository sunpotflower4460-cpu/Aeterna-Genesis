"""light.py : even white of light. E = slowly varying light field at a band edge (so it spreads alike in 3 directions), G = pumped material that adds light, Q = material that takes light.
  E_t = (i + d) lap E + (G - Q - 1) E ,  G_t = cg (g0 + S - G - G |E|^2 / be) ,  S_t = -cs S ,  Q_t = cq (a0 - Q - Q |E|^2)
G, Q fast (cg, cq -> inf) = the law of Veretenov, Fedorov, Rosanov 2018 (they placed the ring by hand; here nothing is placed).
S = an even store above the pumped material that runs into it and is used up by itself (S(0) = S0).
White: E = tiny noise, Q = a0, G = g0 + S0, the same at every place. If g0 + S0 > 1 + a0 light grows out of the noise; G then goes by its own law towards g0 < 1 + a0, where no-light is stable again. Nothing is touched after t = 0.
Units: length and time of the law. PUT IN: g0, a0, be, cg, cq, d, S0, cs. NOT put in: lumps, holes, rings, twists, a beat."""
import numpy as np
from scipy.fft import fftn, ifftn


def grow(P, seed, T, n=64, L=48., dt=.05, every=4., keep=None, book=None, E0=None):
    d, g0, a0, be, cg, cq = (float(P[x]) for x in ("d", "g0", "a0", "be", "cg", "cq")); r = np.random.default_rng(seed); sh = (n,) * 3; h = L / n; q = 2 * np.pi * np.fft.fftfreq(n, h); k2 = q[:, None, None] ** 2 + q[None, :, None] ** 2 + q[None, None, :] ** 2
    E = float(P.get("noise", 1e-3)) * (r.normal(size=sh) + 1j * r.normal(size=sh)) / np.sqrt(2) if E0 is None else E0.astype(complex); S0, cs = float(P["S0"]), float(P["cs"]); G = np.full(sh, g0 + S0); Q = np.full(sh, a0)
    if E0 is not None: I = abs(E) ** 2; G = g0 / (1 + I / be); Q = a0 / (1 + I)
    lin = np.exp((1j + d) * -k2 * dt); ns = round(T / dt); ev = round(every / dt); O = []; inn = out = 0.
    for i in range(ns + 1):
        I = abs(E) ** 2
        if i % ev == 0: O.append((I.astype("f4"), np.angle(E).astype("f2"), G.astype("f2"), Q.astype("f2")) if keep is None else keep(E, G, Q)); m = float(I.mean()) if i else float(I.mean())
        if book is not None and i % 20 == 0: book.append((i * dt, float(I.mean()), float(I.max()), float(G.mean()), 2 * float((G * I).mean()), 2 * float(((1 + Q) * I).mean())))
        if m < 1e-12 and i * dt > 100: break
        for z in (0, 1):   # materials half, light full, materials half
            wg = cg * (1 + I / be); gs = g0 + S0 * np.exp(-cs * (i + .5) * dt); G = gs * cg / wg + (G - gs * cg / wg) * np.exp(-wg * dt / 2); wq = cq * (1 + I); Q = a0 * cq / wq + (Q - a0 * cq / wq) * np.exp(-wq * dt / 2)
            if z == 0: s = np.exp((G - Q - 1) * dt / 2); E = ifftn(fftn(E * s) * lin); E *= s; I = abs(E) ** 2
    return O


if __name__ == "__main__":
    P = dict(d=.06, g0=2.11, a0=2., be=10., cg=.05, cq=5., S0=4., cs=.05, noise=1e-3)
    I = np.linspace(0, 20, 20001)
    for g in (1.9, 2., 2.05, 2.11, 2.2, 2.3): f = g / (1 + I / 10) - 2 / (1 + I) - 1; z = np.where(np.diff(np.sign(f)))[0]; print("g0", g, "even light can stay at I =", I[z].round(2), "no-light stable", g < 3)
    b1, b2 = [], []; O1 = grow(P, 1, 40, n=32, L=24, book=b1); O2 = grow(P, 1, 40, n=32, L=24, dt=.025, book=b2); print("step check, light at t=40:", b1[-1][1], b2[2 * (len(b1) - 1) // 1 if len(b2) > 2 * (len(b1) - 1) else -1][1])
