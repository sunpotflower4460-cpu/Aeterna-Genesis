"""flow.py : fuel.py + a real liquid. Slow (viscous) incompressible flow, the same viscosity eta at every place, at rest in the even white; nothing is touched after t=0.
The first time unit is done in finer steps (soft) in every white: the even noise is rough and moves the liquid fast at first.
  eta lap v - grad p + mu grad u = 0 ,  div v = 0 ;   mu = soap's own potential (g + b X). The push comes from the SAME single energy
  (force -u grad g - X grad mu_X; everything that is a pure gradient goes into p). Every field C gets - div(v C).
eta = inf : no flow = fuel.py. "out": food comes back (and waste leaves) only where there is no soap: rate r (1 - th(u)), else r everywhere.
PUT IN: eta, r, DF, even foods. NOT put in: any direction, any flow through a hole."""
import sys
from pathlib import Path
import numpy as np
from scipy.fft import rfftn, irfftn
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "20261224-limited-fuel")]
import fuel
from fuel import run, th


def carry(C, vf, c):
    """what the liquid carries in one step (c = dp/h): amounts pass from cell to cell through shared faces, upwind with the van Leer limiter -> nothing is made or lost, no false ripples"""
    o = np.zeros_like(C)
    for ax, w in enumerate(vf):
        R = lambda q, k: np.roll(q, k, ax); d = R(C, -1) - C; p = R(d, 1) * d; s = np.where(p > 0, 2 * p / np.where(p > 0, R(d, 1) + d, 1), 0); k = w * c; F = np.where(k > 0, k * (C + .5 * (1 - k) * s), k * (R(C, -1) - .5 * (1 + k) * R(s, -1))); o -= F - R(F, 1)
    return o


def grow(par, seed, T, n=48, h=.6, dt=.05, every=4, m=4, e1=2., e2=2., ti=.3, react=True, book=None, soft=((.1, .0005), (1., .0025))):
    a, B0, tau, b, chi, D, Dy, mean, rr, DF, eta = (float(par[x]) for x in ("a", "B", "tau", "b", "chi", "D", "Dy", "mean", "r", "DF", "eta")); out = bool(par.get("out", False)); fl = np.isfinite(eta); r = np.random.default_rng(seed); sh = (n,) * 3; u = float(par.get("un", 1e-2)) * r.normal(size=sh); u += mean - u.mean(); r = np.random.default_rng([seed, 9, int(par.get("hseed", 0))]); no = float(par.get("noise", 1e-2)); X = a * np.maximum(1 + no * r.normal(size=sh), 0); Y = B0 / a * np.maximum(1 + no * r.normal(size=sh), 0)
    A, B, W = np.full(sh, a), np.full(sh, B0), np.zeros(sh); q = 2 * np.pi * np.fft.fftfreq(n, h); g = np.meshgrid(q, q, 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(x * x for x in g); ny = [np.where(abs(x) > np.pi / h - 1e-9, 0, x) * 1j for x in g]; kk = sum(abs(x) ** 2 for x in ny); ik = np.where(kk > 0, 1 / np.where(kk > 0, kk, 1), 0); gf = [(np.exp(1j * x * h) - 1) / h for x in g]; gg = sum(abs(x) ** 2 for x in gf); ig = np.where(gg > 0, 1 / np.where(gg > 0, gg, 1), 0); hs = [np.where(abs(x) > np.pi / h - 1e-9, 0, np.exp(.5j * x * h)) for x in g]; S = k2 * (k2 * k2 + 4 * k2 + 6); bt = lambda Z: irfftn(Z, sh); U = rfftn(u); Uo = Go = None; dp = m * dt; O = []; rI = 0 if out else rr; v = [np.zeros(sh)] * 3; clock = 0.; plan = []
    for t1, d1 in soft: plan += [d1] * round((t1 - clock) / d1); clock = t1
    plan += [dt] * (round((T - clock) / dt) + 1); now = 0.; big = dt; nout = 0; j = 0
    for i, dt in enumerate(plan):
        if i and dt != plan[i - 1]: Uo = Go = None; j = 0
        dp = m * dt; den = 1 + dp * (DF * k2 + rI)
        W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; lu = bt(-k2 * U); w = lu - W1; mu = bt(-k2 * rfftn(w)) - W2 * w + e1 * lu - e2 * W1; G = 0
        if fl:
            du = [bt(d * U) for d in ny]; F = [rfftn(mu * x) for x in du]; s = sum(d * f for d, f in zip(ny, F)) * ik; V = [(f + d * s) * ik / eta for d, f in zip(ny, F)]; v = [bt(x) for x in V]; G = G - rfftn(sum(p * x for p, x in zip(v, du)))
        if now >= nout * every - 1e-6: nout += 1; O.append((np.clip(100 * (u + 1), 0, 255).astype("u1"), *(q.astype("f4") for q in (X, Y, A, B, W)), np.array(v, "f4")))
        if book is not None and i % 20 == 0: book.append((now, float((w * w / 2 + e1 / 2 * u * lu - e2 * ((u * u - 1) ** 2 / 4 + ti * (u - u ** 3 / 3)) + b / chi * (X * np.log(np.maximum(X, 1e-12)) - X - chi * (1 + u) * X)).mean()), float((X + Y + A + W).mean()), float(np.sqrt(sum(p * p for p in v).mean())), float(max(abs(p).max() for p in v)), float(-sum((p * bt(-k2 * rfftn(p))).mean() for p in v) * eta) if fl else 0.))
        if j % m == 0:
            t_ = th(u); c = dp * tau * t_ * react; xy = c * X * X * Y; f1, f2, f3 = c * A, c * B * X, c * X; dr = sum(d * rfftn(X * bt(d * U)) for d in ny) if b else 0; cr = [0] * 5
            if fl: Ff = [f * e for f, e in zip(F, hs)]; sf = sum(np.conj(q) * f for q, f in zip(gf, Ff)) * ig; vf = [bt((f - q * sf) * ig / eta) for q, f in zip(gf, Ff)]; cr = [carry(C, vf, dp / h) for C in (X, Y, A, B, W)]
            ro = dp * rr * np.maximum(1 - t_, 0) if out else 0; fa, fb, fw = (ro * (a - A), ro * (B0 - B), -ro * W) if out else (dp * rr * a, dp * rr * B0, 0)
            X, Y, A, B, W = (np.maximum(q, 0) for q in (bt((rfftn(X + f1 - f2 - f3 + xy + cr[0]) - dp * D * chi * dr) / (1 + dp * D * k2)), bt(rfftn(Y + f2 - xy + cr[1]) / (1 + dp * Dy * k2)), bt(rfftn(A - f1 + fa + cr[2]) / den), bt(rfftn(B - f2 + fb + cr[3]) / den), bt(rfftn(W + f3 + fw + cr[4]) / den)))
        G = G - k2 * rfftn(mu - b * X); G[0, 0, 0] = 0
        N = (U * (1 + dt * S) + dt * G) / (1 + dt * S) if Uo is None else (4 * U - Uo + 2 * dt * (2 * G - Go + S * (2 * U - Uo))) / (3 + 2 * dt * S); Uo, Go, U = U, G, N; u = bt(U); now += dt; j += 1
    return O


if __name__ == "__main__":
    import time
    from concurrent.futures import ProcessPoolExecutor
    P = {**run.LAW, "un": .2, "b": -.2, "chi": -.3, "hseed": 1, "DF": .5, "r": .1}; k = dict(n=24, ti=.3)
    def one(a):
        e, o, rc = a; bk = []; t0 = time.time(); O = grow({**P, "eta": e, "out": o}, 1, 120, book=bk, react=rc, **k); return e, o, rc, np.array(bk), [O[-1][0].astype(float), O[-1][1]], time.time() - t0
    np.seterr(all='ignore'); old = fuel.grow(P, 1, 120, **k)[-1]; same = grow({**P, 'eta': np.inf}, 1, 120, soft=(), **k)[-1]; print('no flow, no soft start = fuel.py:', all(np.array_equal(a, b) for a, b in zip(old, same[:6])))
    with ProcessPoolExecutor(4) as ex:
        for e, o, rc, z, L, s in ex.map(one, [(e, o, rc) for e in (np.inf, 1e6, 10., 1., .1) for o, rc in ((False, True), (False, False), (True, True))]): print("eta", e, "return outside only" if o else "", "react" if rc else "no reactions", "| energy %.4f -> %.4f, largest rise per time %.1e" % (z[0, 1], z[-1, 1], np.diff(z[25:, 1]).max()), "| mean X+Y+A+W %.3f" % z[-1, 2], "| speed late: typical %.4f max %.4f" % (z[60:, 3].mean(), z[60:, 4].max()), "| vs fuel.py soap %.3f X %.3f" % (abs(L[0] - old[0]).mean(), abs(L[1] - old[1]).mean()) if rc and not o else "", "%.0fs" % s, flush=True)
