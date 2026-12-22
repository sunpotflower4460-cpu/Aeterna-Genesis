"""Is whites.c the stated law? The energies are written here again, separately (numpy), and compared.
second-order laws without damping must conserve kinetic + potential energy; first-order ones must follow minus the slope of theirs."""
import subprocess, sys, tempfile
import numpy as np
EXE, D = sys.argv[1], tempfile.mkdtemp(); n, h = 16, .8
P = lambda f, a, k=1: np.roll(f, -k, a)
g2 = lambda f: sum(((P(f, a) - f) ** 2).sum() for a in range(-3, 0)) / h ** 2


def run(law, T, dt, p, am=.5, seed=3):
    subprocess.run([EXE, law, D + "/o", *map(str, (n, h, dt, T, T if T else 1, seed, am, *p))], check=True)
    return np.fromfile(D + "/o.final").reshape(-1, n, n, n)


def V(law, s, p):
    if law == "arrow":
        e = .5 * g2(s) + p[1] / 4 * (((s ** 2).sum(0) - 1) ** 2).sum()
        for a, b in ((-3, -2), (-2, -1), (-3, -1)):
            A, B = P(s, a) - s, P(s, b) - s; A, B = (A + P(A, b)) / 2 / h, (B + P(B, a)) / 2 / h
            e += .5 * p[0] * ((A ** 2).sum(0) * (B ** 2).sum(0) - (A * B).sum(0) ** 2).sum()
        return e
    if law == "two":
        a, b = (s[:2] ** 2).sum(0), (s[2:] ** 2).sum(0)
        return .5 * g2(s) + .5 * (p[0] / 4 * (a - 1) ** 2 + p[1] / 4 * (b - p[2]) ** 2 + p[3] * a * b).sum()
    if law == "light":
        f = s[0] + 1j * s[1]; t = s[2:]; e = p[1] / 4 * ((abs(f) ** 2 - 1) ** 2).sum()
        for d in range(3):
            e += .5 * (abs(np.exp(-1j * t[d]) * P(f, d - 3) - f) ** 2).sum() / h ** 2
            for g in range(d + 1, 3): e += .5 / p[0] ** 2 * ((t[d] + P(t[g], d - 3) - P(t[d], g - 3) - t[g]) ** 2).sum() / h ** 4
        return e
    if law == "nem":
        a, B, C, L, q0 = p; Q = np.array([[s[0], s[1], s[2]], [s[1], s[3], s[4]], [s[2], s[4], -s[0] - s[3]]]); t2 = (Q * Q).sum((0, 1)); t3 = np.einsum("ij...,jk...,ki...", Q, Q, Q)
        e = (a / 2 * t2 - B / 3 * t3 + C / 4 * t2 ** 2).sum() + L / 2 * g2(Q)
        eps = np.zeros((3, 3, 3)); eps[0, 1, 2] = eps[1, 2, 0] = eps[2, 0, 1] = 1; eps[0, 2, 1] = eps[2, 1, 0] = eps[1, 0, 2] = -1
        d = np.stack([(P(Q, a - 3) - P(Q, a - 3, -1)) / 2 / h for a in range(3)])
        return e + 2 * L * q0 * np.einsum("ikl,ijxyz,kljxyz->", eps, Q, d)
    if law == "mag":
        l = sum(P(s, a) + P(s, a, -1) - 2 * s for a in range(-3, 0)) / h ** 2
        return .5 * (-p[0] * g2(s) + p[1] * (l ** 2).sum() - p[2] * (s[2] ** 2).sum())


say = lambda ok, t, *x: print("PASS" if ok else "FAIL", t, *["%.3g" % v for v in x])
for law, p in (("arrow", (4., 2., 0.)), ("two", (2., 1., 1.3, 1.2, 0., 0., 0.)), ("light", (1., 1., 0.))):
    E = []
    for dt in (.01, .005):
        r = []
        for T in (dt, 4):                     # velocities live half a step back: average the two half steps
            s = run(law, T, dt, p); m = len(s) // 2; x, v = s[:m], s[m:]; q = run(law, T + dt, dt, p); u = (v + q[m:]) / 2
            w = np.ones(m)
            if law == "light": w[2:] = 1 / p[0] ** 2 / h ** 2
            r.append(.5 * (w[:, None, None, None] * u ** 2).sum() + V(law, x, p))
        E.append(abs(r[1] / r[0] - 1))
    say(E[1] < 2e-3 and E[1] < .5 * E[0], law + ": energy kept, better with smaller steps", *E)
    if law == "light":
        s = run(law, 4, .01, p); f, e = s[0] + 1j * s[1], s[7:]; pi = s[5] + 1j * s[6]
        gauss = sum(e[d] - P(e[d], d - 3, -1) for d in range(3)) / h ** 2 - p[0] ** 2 * np.imag(np.conj(f) * pi); say(abs(gauss).max() < .03 * abs(e).max(), "light: Gauss' law", abs(gauss).max(), abs(e).max())
rng = np.random.default_rng(0)
for law, p in (("nem", (-.3, 1., 1., 1., .4)), ("mag", (1., 1., .3, 0.3))):
    s0, dt = run(law, 0, 1e-4, p), 1e-4; r = (run(law, dt, dt, p) - s0) / dt; bad = 0
    for _ in range(6):
        c = tuple(rng.integers(0, n, 3)); g = []
        for m in range(len(s0)):
            e = []
            for u in (1e-4, -1e-4): q = s0.copy(); q[(m,) + c] += u; e.append(V(law, q, p))
            g.append((e[0] - e[1]) / 2e-4)
        g = -np.array(g); got = r[(slice(None),) + c]
        if law == "nem": want = None; xx, xy, xz, yy, yz = g; want = np.array([(2 * xx - yy) / 3, xy / 2, xz / 2, (2 * yy - xx) / 3, yz / 2])
        else: v = s0[(slice(None),) + c]; want = -np.cross(v, g) + p[3] * (g - v * (v @ g))
        bad = max(bad, abs(got - want).max() / abs(want).max())
    say(bad < 1e-2, law + ": moves down the slope of the energy", bad)
for law, p in (("gp", (0., 1.5, 1., 0.)),):
    a, b = [run(law, T, .005, p) for T in (0, 4)]
    Hh = lambda s: .5 * g2(s) + ((.5 * ((s[:2] ** 2).sum(0) - 1) ** 2) + .5 * ((s[2:] ** 2).sum(0) - p[2]) ** 2 + p[1] * (s[:2] ** 2).sum(0) * (s[2:] ** 2).sum(0)).sum()
    say(abs(Hh(b) / Hh(a) - 1) < 1e-4, "gp: energy kept without the bath", Hh(b) / Hh(a) - 1)

a, b = [run("gp", T, .005, (0., 1.5, 1., 0., 0., 2., .1)) for T in (0, 4)]; A2 = lambda s: (s[2:] ** 2).sum()
say(abs(A2(b) / A2(a) - 1) < 1e-4 and Hh(b) < .99 * Hh(a), "gp: conserving friction keeps the amount, lowers the energy", A2(b) / A2(a) - 1, Hh(b) / Hh(a))
