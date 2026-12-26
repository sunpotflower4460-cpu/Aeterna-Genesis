"""split.py : 20261225-pull-food/pull.py + two switches, both CONTROLS and not laws of nature. The chemistry X reaches the soap by two ways only: it is the stuff soap is MADE of, and it PUSHES on the shape (b).
  par["mkavg"] : soap is made from M, the running average of X over tm, at the same rate   par["puavg"] : the shape is pushed by M and not by X.   Neither: bit-identical to pull.py (test.py).
--- pull.py : 20261225-living-ring/living.py + ONE term in the energy of the dissolved molecules: g A X (food A and product X attract if g < 0), the same at every place and time.
  From this single energy both move:  A gets + DF g div(A grad X) ,  X gets + D g div(X grad A)   (each with its own mobility; nothing is made or lost).
  In an even white all gradients are 0, so the term does nothing there. g = 0, wash = 0: bit-identical to living.py (test.py).
  par["wash"] = 1: X and Y that have leaked out of the soap leave with the same rate r (1 - th(u)) as the waste (before, only the waste left and the X of the first white stayed outside for ever).
  par["tm"] > 0 is a CONTROL, not a law of nature: A is pulled by M, the running average of X over a time tm (dM/dt = (X - M)/tm): the same pull on average, without the beat in it.
  PUT IN: that A and X attract, how strongly. NOT put in: any beat, any direction, that a beat brings more than a steady X.
--- living.py : 20261225-flow-food/flow2.py + the soap itself is made from the product of the chemistry and falls apart, by the same law at EVERY place and time:
     X -> soap  (rate kp th(u) X: inside soap like all the other reactions)      soap -> waste W  (rate kd c),   c = (u - U0)/2 = amount of soap, U0 = -1.3 (as in 20261223-eating-soap)
  thin broth: soap molecules also come in evenly, kd cb at every place (cb = the thin amount that would be there without any food; 0 = none).
  so food A -> X -> soap -> W: matter A + X + Y + c + W is conserved but for what comes in (A) and goes out (W) outside the soap. kp = kd = 0: bit-identical to flow2.py (test.py).
  A single soap molecule lives 1/kd on average whatever piece it is in: of the soap there at t0 at most exp(-kd (t - t0)) is left. No dye is needed.
  par["slim"]: kept frames without the flow, budget as box means (all, in soap) only: less memory, same run.
  PUT IN: the two rates, even. NOT put in: where soap is made, how big a piece is, whether it lasts, any beat."""
import sys
from pathlib import Path
import numpy as np
from scipy.fft import rfftn, irfftn
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "20261224-limited-fuel")]; U0 = -1.3
import fuel
from fuel import run, th


def carry(C, vf, c):
    """what the liquid carries in one step (c = dp/h): amounts pass from cell to cell through shared faces, upwind with the van Leer limiter -> nothing is made or lost, no false ripples"""
    o = np.zeros_like(C)
    for ax, w in enumerate(vf):
        R = lambda q, k: np.roll(q, k, ax); d = R(C, -1) - C; p = R(d, 1) * d; s = np.where(p > 0, 2 * p / np.where(p > 0, R(d, 1) + d, 1), 0); k = w * c; F = np.where(k > 0, k * (C + .5 * (1 - k) * s), k * (R(C, -1) - .5 * (1 + k) * R(s, -1))); o -= F - R(F, 1)
    return o


def finer(q, n):
    """the same smooth function on n^3 points (Fourier)"""
    m = q.shape[0]; F = np.fft.fftshift(np.fft.fftn(q)); p = (n - m) // 2; assert (n - m) % 2 == 0; F[0], F[:, 0], F[:, :, 0] = 0, 0, 0; return np.fft.ifftn(np.fft.ifftshift(np.pad(F, (p, n - m - p)))).real * (n / m) ** 3


def grow(par, seed, T, n=48, h=.6, dt=.05, every=4, m=4, e1=2., e2=2., ti=.3, react=True, book=None, soft=((.1, .0005), (1., .0025)), watch=None, budget=False, n0=None):
    a, B0, tau, b, chi, D, Dy, mean, rr, DF, eta = (float(par[x]) for x in ("a", "B", "tau", "b", "chi", "D", "Dy", "mean", "r", "DF", "eta")); out = bool(par.get("out", False)); fl = np.isfinite(eta); g_ = float(par.get("g", 0)); ws = float(par.get("wash", 0)); tm = float(par.get("tm", 0)); mk, pu = bool(par.get("mkavg")), bool(par.get("puavg")); kp, kd, cb = float(par.get("kp", 0)), float(par.get("kd", 0)), float(par.get("cb", 0)); src = 0; r = np.random.default_rng(seed); sh0 = (n,) * 3; n0 = n0 or n; sh = (n0,) * 3; u = float(par.get("un", 1e-2)) * r.normal(size=sh); u += mean - u.mean(); r = np.random.default_rng([seed, 9, int(par.get("hseed", 0))]); no = float(par.get("noise", 1e-2)); X = a * np.maximum(1 + no * r.normal(size=sh), 0); Y = B0 / a * np.maximum(1 + no * r.normal(size=sh), 0)
    if n0 != n: u, X, Y = (finer(q, n) for q in (u, X, Y)); X, Y = np.maximum(X, 0), np.maximum(Y, 0)
    sh = sh0; Z8 = np.zeros((8, n, n, n), "f4") if budget else None
    A, B, W = np.full(sh, a * float(par.get("a0", 1))), np.full(sh, B0), np.zeros(sh); q = 2 * np.pi * np.fft.fftfreq(n, h); g = np.meshgrid(q, q, 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(x * x for x in g); ny = [np.where(abs(x) > np.pi / h - 1e-9, 0, x) * 1j for x in g]; kk = sum(abs(x) ** 2 for x in ny); ik = np.where(kk > 0, 1 / np.where(kk > 0, kk, 1), 0); gf = [(np.exp(1j * x * h) - 1) / h for x in g]; gg = sum(abs(x) ** 2 for x in gf); ig = np.where(gg > 0, 1 / np.where(gg > 0, gg, 1), 0); hs = [np.where(abs(x) > np.pi / h - 1e-9, 0, np.exp(.5j * x * h)) for x in g]; S = k2 * (k2 * k2 + 4 * k2 + 6); bt = lambda Z: irfftn(Z, sh); U = rfftn(u); Uo = Go = None; dp = m * dt; O = []; rI = 0 if out else rr; v = [np.zeros(sh)] * 3; clock = 0.; plan = []
    for t1, d1 in soft: plan += [d1] * round((t1 - clock) / d1); clock = t1
    plan += [dt] * (round((T - clock) / dt) + 1); M = None; now = 0.; big = dt; nout = 0; j = 0
    for i, dt in enumerate(plan):
        if i and dt != plan[i - 1]: Uo = Go = None; j = 0
        dp = m * dt; den = 1 + dp * (DF * k2 + rI)
        W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; lu = bt(-k2 * U); w = lu - W1; mu = bt(-k2 * rfftn(w)) - W2 * w + e1 * lu - e2 * W1; G = 0
        if fl:
            du = [bt(d * U) for d in ny]; F = [rfftn(mu * x) for x in du]; s = sum(d * f for d, f in zip(ny, F)) * ik; V = [(f + d * s) * ik / eta for d, f in zip(ny, F)]; v = [bt(x) for x in V]; G = G - rfftn(sum(p * x for p, x in zip(v, du)))
        if now >= nout * every - 1e-6: nout += 1; O.append((np.clip(100 * (u + 1), 0, 255).astype("u1"), *(q.astype("f4") for q in (X, Y, A, B, W)), np.array(v, "f4") if not par.get("slim") else 0) + (() if not budget else (np.stack([Z8.reshape(8, -1).mean(1), (Z8 * (u > 0)).reshape(8, -1).mean(1)]),) if par.get("slim") else (Z8.copy(),))); Z8 = np.zeros_like(Z8) if budget else None
        if book is not None and i % 20 == 0: book.append((now, float((w * w / 2 + e1 / 2 * u * lu - e2 * ((u * u - 1) ** 2 / 4 + ti * (u - u ** 3 / 3)) + b / chi * (X * np.log(np.maximum(X, 1e-12)) - X - chi * (1 + u) * X)).mean()), float((X + Y + A + W).mean()), float(np.sqrt(sum(p * p for p in v).mean())), float(max(abs(p).max() for p in v)), float(-sum((p * bt(-k2 * rfftn(p))).mean() for p in v) * eta) if fl else 0.))
        if j % m == 0:
            t_ = th(u); c = dp * tau * t_ * react; xy = c * X * X * Y; f1, f2, f3 = c * A, c * B * X, c * X; dr = sum(d * rfftn(X * bt(d * U)) for d in ny) if b else 0; cr = [0] * 5; vf = None; pa = px = 0
            if tm: M = X.copy() if M is None else (M + dp / tm * X) / (1 + dp / tm)
            if g_: ax_ = [(d, bt(d * q_), bt(d * z_)) for q_, z_ in [(rfftn(M if tm else X), rfftn(A))] for d in ny]; pa = dp * DF * g_ * sum(d * rfftn(A * gx) for d, gx, _ in ax_); px = dp * D * g_ * sum(d * rfftn(X * ga) for d, _, ga in ax_)
            if fl: Ff = [f * e for f, e in zip(F, hs)]; sf = sum(np.conj(q) * f for q, f in zip(gf, Ff)) * ig; vf = [bt((f - q * sf) * ig / eta) for q, f in zip(gf, Ff)]; cr = [carry(C, vf, dp / h) for C in (X, Y, A, B, W)]
            ro = dp * rr * np.maximum(1 - t_, 0) if out else 0; wx = ws * ro; made = dp * kp * t_ * (M if mk else X) if kp else 0; lost = dp * kd * ((u - U0) / 2 - cb) if kd else 0; src = rfftn(2 * (made - lost) / dp) if kp or kd else 0; fa, fb, fw = (ro * (a - A), ro * (B0 - B), -ro * W) if out else (dp * rr * a, dp * rr * B0, 0)
            if budget: A0, B0_ = A, B
            X, Y, A, B, W = (np.maximum(q, 0) for q in (bt((rfftn(X + f1 - f2 - f3 + xy + cr[0] - made - wx * X) - dp * D * chi * dr + px) / (1 + dp * D * k2)), bt(rfftn(Y + f2 - xy + cr[1] - wx * Y) / (1 + dp * Dy * k2)), bt((rfftn(A - f1 + fa + cr[2]) + pa) / den), bt(rfftn(B - f2 + fb + cr[3]) / den), bt(rfftn(W + f3 + fw + cr[4] + lost) / den)))
            if budget:   # A, B are solved with the new value in the spreading term: spread = change - (all the rest)
                for q, (o_, n_, f_, c_, k_) in enumerate(((A0, A, f1, cr[2], fa), (B0_, B, f2, cr[3], fb))): k_ = k_ - dp * rI * n_; Z8[4 * q] += f_; Z8[4 * q + 1] += c_; Z8[4 * q + 2] += n_ - o_ + f_ - c_ - k_; Z8[4 * q + 3] += k_
            if watch is not None: watch(now, u, vf, dp)
        G = G - k2 * rfftn(mu - b * (M if pu else X)); G[0, 0, 0] = 0; G = G + src
        N = (U * (1 + dt * S) + dt * G) / (1 + dt * S) if Uo is None else (4 * U - Uo + 2 * dt * (2 * G - Go + S * (2 * U - Uo))) / (3 + 2 * dt * S); Uo, Go, U = U, G, N; u = bt(U); now += dt; j += 1
    return O
