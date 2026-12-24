"""fuel.py : same soap and same beating chemistry as rhythm.py, but the two foods are USED UP and come back at a finite rate. Even white; nothing is touched after t=0.
  A -> X ; B + X -> Y ; 2X + Y -> 3X ; X -> W(aste)      rate tau * th(u)
  A_t = -tau th A + DF lap A + r (a - A) ; B_t = -tau th B X + DF lap B + r (B0 - B) ; W_t = tau th X + DF lap W - r W
r is the same at every place (a well-stirred store behind every point). r -> infinity is the old white. PUT IN: r, DF, the even foods. NOT put in: where a ring takes food or lets waste out."""
import sys
from pathlib import Path
import numpy as np
from scipy.fft import rfftn, irfftn
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "20261224-does-breath-protect"), str(H.parent / "20261224-same-ring")]
import run
th = run.rhythm.th


def grow(par, seed, T, n=48, h=.6, dt=.05, every=4, m=4, e1=2., e2=2., ti=.3, react=True, book=None):
    a, B0, tau, b, chi, D, Dy, mean, rr, DF = (float(par[x]) for x in ("a", "B", "tau", "b", "chi", "D", "Dy", "mean", "r", "DF")); r = np.random.default_rng(seed); sh = (n,) * 3; u = float(par.get("un", 1e-2)) * r.normal(size=sh); u += mean - u.mean(); r = np.random.default_rng([seed, 9, int(par.get("hseed", 0))]); no = float(par.get("noise", 1e-2)); X = a * np.maximum(1 + no * r.normal(size=sh), 0); Y = B0 / a * np.maximum(1 + no * r.normal(size=sh), 0)
    A, B, W = np.full(sh, a), np.full(sh, B0), np.zeros(sh); q = 2 * np.pi * np.fft.fftfreq(n, h); g = np.meshgrid(q, q, 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(x * x for x in g); ny = [np.where(abs(x) > np.pi / h - 1e-9, 0, x) * 1j for x in g]; S = k2 * (k2 * k2 + 4 * k2 + 6); bt = lambda Z: irfftn(Z, sh); U = rfftn(u); Uo = Go = None; dp = m * dt; O = []; den = 1 + dp * (DF * k2 + rr)
    for i in range(round(T / dt) + 1):
        if i % round(every / dt) == 0: O.append((np.clip(100 * (u + 1), 0, 255).astype("u1"), X.astype("f4"), Y.astype("f4"), A.astype("f4"), B.astype("f4"), W.astype("f4")))
        if i % m == 0:
            c = dp * tau * th(u) * react; xy = c * X * X * Y; f1, f2, f3 = c * A, c * B * X, c * X; dr = sum(d * rfftn(X * bt(d * U)) for d in ny) if b else 0
            if book is not None: book.append((i * dt, float((X + Y + A + W).mean()), float(f1.mean()), float(f2.mean()), float(A.mean()), float(W.mean())))
            X, Y = np.maximum(bt((rfftn(X + f1 - f2 - f3 + xy) - dp * D * chi * dr) / (1 + dp * D * k2)), 0), np.maximum(bt(rfftn(Y + f2 - xy) / (1 + dp * Dy * k2)), 0)
            A, B, W = np.maximum(bt(rfftn(A - f1 + dp * rr * a) / den), 0), np.maximum(bt(rfftn(B - f2 + dp * rr * B0) / den), 0), np.maximum(bt(rfftn(W + f3) / den), 0)
        W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; lu = bt(-k2 * U); w = lu - W1; G = -k2 * rfftn(bt(-k2 * rfftn(w)) - W2 * w + e1 * lu - e2 * W1 - b * X); G[0, 0, 0] = 0
        N = (U * (1 + dt * S) + dt * G) / (1 + dt * S) if Uo is None else (4 * U - Uo + 2 * dt * (2 * G - Go + S * (2 * U - Uo))) / (3 + 2 * dt * S); Uo, Go, U = U, G, N; u = bt(U)
    return O


if __name__ == "__main__":
    P = {**run.LAW, "un": .2, "b": -.2, "chi": -.3, "hseed": 1, "DF": .5}; T = 120; k = dict(n=24, ti=.4); old = run.rhythm.grow(P, 1, T, **k); f = lambda O: np.array([o[1][o[0] > 100].mean() if (o[0] > 100).any() else 0 for o in O[10:]])
    for r in (1e4, 20, 1, .1):
        bk = []; O = grow({**P, "r": r}, 1, T, book=bk, **k); Z = np.array(bk); print("r", r, "largest X difference from the old white %.4f" % abs(f(O) - f(old)).max(), "soap differs by %.3f (hundredths, mean)" % abs(O[-1][0].astype(float) - old[-1][0]).mean(), "A, B left in soap %.2f %.2f" % (O[-1][3][O[-1][0] > 100].mean(), O[-1][4][O[-1][0] > 100].mean()))
        dp = .2; M, A, W = Z[:, 1], Z[:, 4], Z[:, 5]; ex = dp * r * (P["a"] - A[1:] - W[1:]); print("   count of matter A+X+Y+W: change - (in - out), largest per step %.1e of %.2f" % (abs(np.diff(M) - ex).max(), M[-1]))
