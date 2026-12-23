"""Soap u, food s and a stuff A that lives on the food; even white; nothing is touched after t = 0.
  reactions (mass action): food enters everywhere alike, s -> out ; S + A -> 2 A, helped by soap (rate g th(u)) ; A -> waste (rate k)
  energy: soap(u) + (b/chi) * mean[ A ln A - A - chi (1 + u) A ]    A likes to be in soap, so soap is drawn to A with the same strength
  s_t = F (1 - s) - g th(u) s A + Ds lap s
  A_t = g th(u) s A - k A + D div( grad A - chi A grad u )
  u_t = lap( soap mu - b A )
Without the reactions this only runs downhill. With them energy flows through all the time, so a lasting beat is allowed - not promised.
The chemistry alone (u fixed and even) can not beat: trace = -F - g th A < 0, determinant = k g th A > 0 at its only living state.
Works on a batch: arrays are (batch, space...), every parameter may be an array over the batch."""
import numpy as np
from scipy.fft import rfftn, irfftn


def th(u): return np.clip((1 + u) / 2, 0, 1.5)


def grow(par, seeds, T, n=48, h=.6, dt=.05, dim=3, every=5, e1=2., e2=2., ti=.3, m=4, keep=True, soap=True, chem=True, energy=None):
    B = len(seeds); q = {k: np.asarray(v, float).reshape(-1, *(1,) * dim) for k, v in par.items()}; F, g, k, b, chi, D, Ds, mean = (q[x] for x in ("F", "g", "k", "b", "chi", "D", "Ds", "mean")); ax = tuple(range(1, dim + 1)); shape = (B,) + (n,) * dim
    noise = np.array([np.random.default_rng(x).normal(size=(n,) * dim) for x in seeds]); u = 1e-2 * noise; u += mean - u.mean(ax, keepdims=True); s = np.ones(shape); A = np.full(shape, .1) * (1 + 1e-2 * np.array([np.random.default_rng([x, 9]).normal(size=(n,) * dim) for x in seeds]))
    kk = 2 * np.pi * np.fft.fftfreq(n, h); a = np.meshgrid(*[kk] * (dim - 1), 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(x * x for x in a)[None]; ny = [np.where(abs(x) > np.pi / h - 1e-9, 0, x)[None] * 1j for x in a]
    S = k2 * (k2 * k2 + 4 * k2 + 6); ft = lambda x: rfftn(x, axes=ax); bt = lambda X: irfftn(X, shape[1:], axes=ax); U = ft(u); Uo = Go = None; dp = m * dt; out = []; log = []; zero = (slice(None),) + (0,) * dim
    for i in range(round(T / dt) + 1):
        if i % round(every / dt) == 0:
            c = u > 0; log.append(np.array([c.mean(ax), A.mean(ax), s.mean(ax), (A * c).sum(ax) / np.maximum(c.sum(ax), 1), u.max(ax), np.maximum(u + .5, 0).mean(ax)]))
            if keep: out.append((np.clip(100 * (u + 1), 0, 255).astype("u1"), A.astype("f4")))
        if i % m == 0 and chem is not None:
            up = g * th(u) * s * A if chem else 0 * A; dr = sum(d * ft(A * bt(d * U)) for d in ny)
            s = bt(ft(s + dp * ((F * (1 - s) if chem else 0) - up)) / (1 + dp * Ds * k2)); A = np.maximum(bt((ft(A + dp * (up - (k * A if chem else 0))) - dp * D * chi * dr) / (1 + dp * D * k2)), 0)
        if energy is not None and i % 20 == 0:
            lu = bt(-k2 * U); w = lu - (u ** 3 - u + ti * (1 - u * u)); energy.append((w * w / 2 + e1 / 2 * u * lu - e2 * ((u * u - 1) ** 2 / 4 + ti * (u - u ** 3 / 3)) + b / chi * (A * np.log(np.maximum(A, 1e-12)) - A - chi * (1 + u) * A)).mean(ax))
        if not soap: continue
        W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; lu = bt(-k2 * U); w = lu - W1
        G = -k2 * ft(bt(-k2 * ft(w)) - W2 * w + e1 * lu - e2 * W1 - b * A); G[zero] = 0
        N = (U * (1 + dt * S) + dt * G) / (1 + dt * S) if Uo is None else (4 * U - Uo + 2 * dt * (2 * G - Go + S * (2 * U - Uo))) / (3 + 2 * dt * S); Uo, Go, U = U, G, N; u = bt(U)
    return np.array(log), out   # log: (time, [soap share, A, food, A in soap, highest u, smooth amount in soap], batch)   use the last for beats: counting cells makes a swimming piece look like a beat


def lasting(y):
    """a beat that goes on: second half, trend off; same rule as fed-whites' breathes, and the last quarter still swings at least .7 of the one before"""
    y = np.log(np.maximum(np.asarray(y, float), 1e-9)); y = y[len(y) // 2:]; m = len(y); x = np.arange(m)
    if not np.isfinite(y).all(): return dict(yes=False, bad=True)
    y = y - np.polyval(np.polyfit(x, y, 1), x); P = abs(np.fft.rfft(y * np.hanning(m))) ** 2; P[0] = 0; j = int(P.argmax()); sh = P[max(j - 1, 0):j + 2].sum() / max(P.sum(), 1e-30); r = y[m // 2:].std() / max(y[:m // 2].std(), 1e-30)
    return dict(yes=bool(j >= 3 and y.std() > .02 and sh > .5 and r > .7), turns=j, spread=round(float(y.std()), 4), share=round(float(sh), 2), keeps=round(float(r), 2))


if __name__ == "__main__":
    P = dict(F=[.02] * 2, g=[1.] * 2, k=[.3] * 2, b=[.5, 1.5], chi=[1.] * 2, D=[.2] * 2, Ds=[.5] * 2, mean=[-.7] * 2); e = []
    L, _ = grow(P, [1, 2], 200, dim=1, chem=False, energy=e); e = np.array(e); d = np.diff(e, axis=0); print("no reactions: energy", e[0], "->", e[-1], "largest rise", d.max(0), "A kept", np.ptp(L[:, 1], axis=0))
