"""film.py : 20270110-bag/film.py + ONE thing decided before t = 0: where food comes back. par["edge"] = True: only in the outermost layer of cells of the box (water there), towards Ae, Be, at rate re; elsewhere food only spreads and is eaten. No edge: the same code path as before, bit for bit (check.py).
film.py : 20270109-one-ring/film.py, the same law and steps, that films Y too (u, A, B, Y). It only looks (check.py).
slowkeep.py : 20270107-slow-soap/slow.py, the same law and the same steps, that ALSO keeps the time-mean of soap u, its pace factor th(u), X, Y and the foods A, B over the last stretch (keep). It only looks (check.py: same records bit for bit).
slow.py : 20261225-flow-food/flow2.py with ONE number more: M, how easily the soap moves: du/dt = M lap(mu - b X). Uniform, fixed before t=0. The single energy is the same for every M, so resting shapes are the same; only the pace of the soap changes. M = 1: bit-identical (check.py).
Records keep only soap and X. No liquid flow here (eta = inf)."""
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


def finer(q, n):
    """the same smooth function on n^3 points (Fourier)"""
    m = q.shape[0]; F = np.fft.fftshift(np.fft.fftn(q)); p = (n - m) // 2; assert (n - m) % 2 == 0; F[0], F[:, 0], F[:, :, 0] = 0, 0, 0; return np.fft.ifftn(np.fft.ifftshift(np.pad(F, (p, n - m - p)))).real * (n / m) ** 3


def grow(par, seed, T, n=48, h=.6, dt=.05, every=4, m=4, e1=2., e2=2., ti=.3, react=True, book=None, soft=((.1, .0005), (1., .0025)), watch=None, budget=False, n0=None, keep=None, film=None):
    a, B0, tau, b, chi, D, Dy, mean, rr, DF, eta = (float(par[x]) for x in ("a", "B", "tau", "b", "chi", "D", "Dy", "mean", "r", "DF", "eta")); out = bool(par.get("out", False)); fl = np.isfinite(eta); assert not fl; M = float(par.get("M", 1.)); r = np.random.default_rng(seed); sh0 = (n,) * 3; n0 = n0 or n; sh = (n0,) * 3; u = float(par.get("un", 1e-2)) * r.normal(size=sh); u += mean - u.mean(); r = np.random.default_rng([seed, 9, int(par.get("hseed", 0))]); no = float(par.get("noise", 1e-2)); X = a * np.maximum(1 + no * r.normal(size=sh), 0); Y = B0 / a * np.maximum(1 + no * r.normal(size=sh), 0)
    if n0 != n: u, X, Y = (finer(q, n) for q in (u, X, Y)); X, Y = np.maximum(X, 0), np.maximum(Y, 0)
    rim = None
    if par.get("edge"): assert out; rim = np.zeros(sh0); c_ = [int(q) % n for q in par.get("at", (0, 0, 0))]; rim[[c_[0], c_[0] - 1]] = 1; rim[:, [c_[1], c_[1] - 1]] = 1; rim[:, :, [c_[2], c_[2] - 1]] = 1   # the box is periodic for the soap; the edge lies at index at-1, at
    sh = sh0; Z8 = np.zeros((8, n, n, n), "f4") if budget else None
    A, B, W = np.full(sh, a), np.full(sh, B0), np.zeros(sh); q = 2 * np.pi * np.fft.fftfreq(n, h); g = np.meshgrid(q, q, 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(x * x for x in g); ny = [np.where(abs(x) > np.pi / h - 1e-9, 0, x) * 1j for x in g]; kk = sum(abs(x) ** 2 for x in ny); ik = np.where(kk > 0, 1 / np.where(kk > 0, kk, 1), 0); gf = [(np.exp(1j * x * h) - 1) / h for x in g]; gg = sum(abs(x) ** 2 for x in gf); ig = np.where(gg > 0, 1 / np.where(gg > 0, gg, 1), 0); hs = [np.where(abs(x) > np.pi / h - 1e-9, 0, np.exp(.5j * x * h)) for x in g]; S = M * k2 * (k2 * k2 + 4 * k2 + 6); bt = lambda Z: irfftn(Z, sh); U = rfftn(u); Uo = Go = None; dp = m * dt; O = []; rI = 0 if out else rr; v = [np.zeros(sh)] * 3; clock = 0.; plan = []
    for t1, d1 in soft: plan += [d1] * round((t1 - clock) / d1); clock = t1
    plan += [dt] * (round((T - clock) / dt) + 1); now = 0.; big = dt; nout = 0; j = 0
    for i, dt in enumerate(plan):
        if i and dt != plan[i - 1]: Uo = Go = None; j = 0
        dp = m * dt; den = 1 + dp * (DF * k2 + rI)
        W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; lu = bt(-k2 * U); w = lu - W1; mu = bt(-k2 * rfftn(w)) - W2 * w + e1 * lu - e2 * W1; G = 0
        if fl:
            du = [bt(d * U) for d in ny]; F = [rfftn(mu * x) for x in du]; s = sum(d * f for d, f in zip(ny, F)) * ik; V = [(f + d * s) * ik / eta for d, f in zip(ny, F)]; v = [bt(x) for x in V]; G = G - rfftn(sum(p * x for p, x in zip(v, du)))
        if now >= nout * every - 1e-6: nout += 1; O.append((np.clip(100 * (u + 1), 0, 255).astype("u1"), X.astype("f4")))
        if keep is not None and len(O) > keep.get("seen", 0) and now >= keep["from"] - 1e-6:
            for k_, q_ in zip(("u", "th", "X", "Y", "A", "B"), (u, th(u), X, Y, A, B)): keep[k_] = keep.get(k_, 0) + q_
            keep["n"], keep["seen"] = keep.get("n", 0) + 1, len(O)
        if film is not None and len(O) > film.get("seen", 0) and now >= film["from"] - 1e-6: film.setdefault("t", []).append(now); film.setdefault("F", []).append(tuple(q_.astype("f4") for q_ in (u, A, B, Y))); film["seen"] = len(O)
        if book is not None and i % 20 == 0: book.append((now, float((w * w / 2 + e1 / 2 * u * lu - e2 * ((u * u - 1) ** 2 / 4 + ti * (u - u ** 3 / 3)) + b / chi * (X * np.log(np.maximum(X, 1e-12)) - X - chi * (1 + u) * X)).mean()), float((X + Y + A + W).mean()), float(np.sqrt(sum(p * p for p in v).mean())), float(max(abs(p).max() for p in v)), float(-sum((p * bt(-k2 * rfftn(p))).mean() for p in v) * eta) if fl else 0.))
        if j % m == 0:
            t_ = th(u); c = dp * tau * t_ * react; xy = c * X * X * Y; f1, f2, f3 = c * A, c * B * X, c * X; dr = sum(d * rfftn(X * bt(d * U)) for d in ny) if b else 0; cr = [0] * 5; vf = None
            if fl: Ff = [f * e for f, e in zip(F, hs)]; sf = sum(np.conj(q) * f for q, f in zip(gf, Ff)) * ig; vf = [bt((f - q * sf) * ig / eta) for q, f in zip(gf, Ff)]; cr = [carry(C, vf, dp / h) for C in (X, Y, A, B, W)]
            ro = dp * rr * np.maximum(1 - t_, 0) if out else 0; fa, fb, fw = (ro * (a - A), ro * (B0 - B), -ro * W) if out else (dp * rr * a, dp * rr * B0, 0)
            if rim is not None: ro = dp * float(par["re"]) * np.maximum(1 - t_, 0) * rim; ro = ro / (1 + ro); fa, fb, fw = ro * (float(par["Ae"]) - A), ro * (float(par["Be"]) - B), -ro * W
            if budget: A0, B0_ = A, B
            X, Y, A, B, W = (np.maximum(q, 0) for q in (bt((rfftn(X + f1 - f2 - f3 + xy + cr[0]) - dp * D * chi * dr) / (1 + dp * D * k2)), bt(rfftn(Y + f2 - xy + cr[1]) / (1 + dp * Dy * k2)), bt(rfftn(A - f1 + fa + cr[2]) / den), bt(rfftn(B - f2 + fb + cr[3]) / den), bt(rfftn(W + f3 + fw + cr[4]) / den)))
            if budget:   # A, B are solved with the new value in the spreading term: spread = change - (all the rest)
                for q, (o_, n_, f_, c_, k_) in enumerate(((A0, A, f1, cr[2], fa), (B0_, B, f2, cr[3], fb))): k_ = k_ - dp * rI * n_; Z8[4 * q] += f_; Z8[4 * q + 1] += c_; Z8[4 * q + 2] += n_ - o_ + f_ - c_ - k_; Z8[4 * q + 3] += k_
            if watch is not None: watch(now, u, vf, dp)
        G = G - M * k2 * rfftn(mu - b * X); G[0, 0, 0] = 0
        N = (U * (1 + dt * S) + dt * G) / (1 + dt * S) if Uo is None else (4 * U - Uo + 2 * dt * (2 * G - Go + S * (2 * U - Uo))) / (3 + 2 * dt * S); Uo, Go, U = U, G, N; u = bt(U); now += dt; j += 1
    return O
