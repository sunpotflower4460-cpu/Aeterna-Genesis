"""Soap u and a known beating chemistry (Brusselator, mass action, its helpers live in the soap); even white; nothing is touched after t = 0.
  -> X ; B + X -> Y ; 2X + Y -> 3X ; X ->      all at rate tau * th(u)
  X_t = tau th(u) [a - (B+1) X + X^2 Y] + D div( grad X - chi X grad u ) ;  Y_t = tau th(u) [B X - X^2 Y] + Dy lap Y
  u_t = lap( soap mu - b X )            same single energy as breath.py: X and soap push each other with the same strength
PUT IN: the beat of each place. NOT put in: whether places turn together, rings, sizes. Every place has a turn (phase of (X - a, Y - B/a)).
soap=False: u stays even at u0 = the medium without soap."""
import numpy as np
from scipy.fft import rfftn, irfftn
import breath
th = breath.th


def grow(par, seed, T, n=32, h=.6, dt=.05, every=4, m=4, e1=2., e2=2., ti=.3, soap=True, react=True, u0=.45, energy=None, full=None):
    a, B, tau, b, chi, D, Dy, mean = (float(par[x]) for x in ("a", "B", "tau", "b", "chi", "D", "Dy", "mean")); r = np.random.default_rng(seed); sh = (n,) * 3; u = float(par.get("un", 1e-2)) * r.normal(size=sh); u += mean - u.mean(); r = np.random.default_rng([seed, 9, int(par.get("hseed", 0))]); no = float(par.get("noise", 1e-2)); X = a * np.maximum(1 + no * r.normal(size=sh), 0); Y = B / a * np.maximum(1 + no * r.normal(size=sh), 0)
    if not soap: u[:] = u0
    q = 2 * np.pi * np.fft.fftfreq(n, h); g = np.meshgrid(q, q, 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(x * x for x in g); ny = [np.where(abs(x) > np.pi / h - 1e-9, 0, x) * 1j for x in g]; S = k2 * (k2 * k2 + 4 * k2 + 6); bt = lambda Z: irfftn(Z, sh); U = rfftn(u); Uo = Go = None; dp = m * dt; O = []
    for i in range(round(T / dt) + 1):
        if i % round(every / dt) == 0: O.append((np.clip(100 * (u + 1), 0, 255).astype("u1"), X.astype("f4"), Y.astype("f4")))
        if full is not None and i * dt >= full[0] - 1e-9 and i % full[1] == 0: full.append((u.copy(), X.copy(), Y.copy()))
        if energy is not None and i % 20 == 0: lu = bt(-k2 * U); w = lu - (u ** 3 - u + ti * (1 - u * u)); energy.append(float((w * w / 2 + e1 / 2 * u * lu - e2 * ((u * u - 1) ** 2 / 4 + ti * (u - u ** 3 / 3)) + b / chi * (X * np.log(np.maximum(X, 1e-12)) - X - chi * (1 + u) * X)).mean()))
        if i % m == 0:
            c = tau * th(u) * react; xy = X * X * Y; dr = sum(d * rfftn(X * bt(d * U)) for d in ny) if soap else 0
            X, Y = np.maximum(bt((rfftn(X + dp * c * (a - (B + 1) * X + xy)) - dp * D * chi * dr) / (1 + dp * D * k2)), 0), np.maximum(bt(rfftn(Y + dp * c * (B * X - xy)) / (1 + dp * Dy * k2)), 0)
        if not soap: continue
        W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; lu = bt(-k2 * U); w = lu - W1; G = -k2 * rfftn(bt(-k2 * rfftn(w)) - W2 * w + e1 * lu - e2 * W1 - b * X); G[0, 0, 0] = 0
        N = (U * (1 + dt * S) + dt * G) / (1 + dt * S) if Uo is None else (4 * U - Uo + 2 * dt * (2 * G - Go + S * (2 * U - Uo))) / (3 + 2 * dt * S); Uo, Go, U = U, G, N; u = bt(U)
    return O


def together(X, Y, m, par):
    """do the turns of all places in m point the same way? 1 = all together, near 0 = every way"""
    z = (X[m] - par["a"]) + 1j * (Y[m] - par["B"] / par["a"]); return float(abs((z / np.maximum(abs(z), 1e-9)).mean())), float(np.angle(z.mean())), float(abs(z).mean())


if __name__ == "__main__":
    P = dict(a=1, B=2.5, tau=.2, b=-.2, chi=-.5, D=.05, Dy=.05, mean=-.9); e = []; O = grow(P, 1, 150, n=24, react=False, energy=e); print("no reactions: energy", e[0], "->", e[-1], "largest rise", np.diff(e).max(), "X moved", abs(O[-1][1].mean() - O[0][1].mean()))
    from scipy.integrate import solve_ivp
    c = .2 * th(.45); s = solve_ivp(lambda t, z: [c * (1 - 3.5 * z[0] + z[0] ** 2 * z[1]), c * (2.5 * z[0] - z[0] ** 2 * z[1])], (0, 600), [1.02, 2.5], max_step=.2, rtol=1e-8); per = lambda t, x: np.diff(t[1:][(x[1:] > 1) & (x[:-1] <= 1)])[-4:].mean()
    O = grow({**P, "D": .5, "Dy": .5}, 1, 600, n=8, every=1, soap=False); x = np.array([o[1].mean() for o in O]); print("beat period without soap: careful solver", per(s.t, s.y[0]), "ours", per(np.arange(len(x)), x))
