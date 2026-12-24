"""budget.py : NOT REGISTERED. The whole energy account of a white, from the law itself.
F = soap energy + (b/chi) sum [X ln X - X - chi (1+u) X]   (one energy, see rhythm.py)
 soap moves down g = mu - b X      : heat_u = |grad g|^2          >= 0
 X moves down  p = (b/chi)(ln X - chi (1+u)) : heat_X = D X |grad p|^2 chi/b   >= 0
 the reactions change X and so put energy in or take it out: into = p * tau th(u) (a - (B+1) X + X^2 Y)   (the fuel that keeps the chemistry going is outside this account)
This file keeps every place of the last 90 (u, X, Y every 1); flow.py does the account.
Trap found on the way: u_t taken from the formula at one moment is wrong for the finest ripples (the solver lets them follow slowly), so the work on the soap is taken from how u really moved, and heat only from waves longer than 2.1."""
import os, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.fft import rfftn, irfftn
from compare import run, LAW, H
th = run.rhythm.th; n, h = 48, .6; e1 = e2 = 2.; ti = .3
q = 2 * np.pi * np.fft.fftfreq(n, h); G3 = np.meshgrid(q, q, 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); K2 = sum(x * x for x in G3); NY = [np.where(abs(x) > np.pi / h - 1e-9, 0, x) * 1j for x in G3]; bt = lambda Z: irfftn(Z, (n,) * 3)
def terms(u, X, Y, P):
    b, chi, D, a, B, tau = (P[k] for k in ("b", "chi", "D", "a", "B", "tau")); f = u ** 3 - u + ti * (1 - u * u); f2 = 3 * u * u - 1 - 2 * ti * u; lu = bt(-K2 * rfftn(u)); w = lu - f; mu = bt(-K2 * rfftn(w)) - f2 * w + e1 * lu - e2 * f; X = np.maximum(X, 1e-9); lg = np.log(X)
    es = w * w / 2 + e1 / 2 * u * lu - e2 * ((u * u - 1) ** 2 / 4 + ti * (u - u ** 3 / 3)); ex = b / chi * (X * lg - X - chi * (1 + u) * X); g = rfftn(mu - b * X); hu = sum(bt(d * g) ** 2 for d in NY); U = rfftn(u); FX = rfftn(X); hx = D * (b / chi) * sum((bt(d * FX) - chi * X * bt(d * U)) ** 2 for d in NY) / X
    into = b / chi * (lg - chi * (1 + u)) * tau * th(u) * (a - (B + 1) * X + X * X * Y); ut = bt(-K2 * g); return es, ex, hu, hx, into, b * X * ut, mu
DIR = os.environ.get("FULL_DIR", tempfile.gettempdir())
def one(a):
    k, s, b, react, T0 = a; full = [T0, 20]; run.rhythm.grow({**LAW, "b": b, "chi": 1.5 * b, "hseed": 1}, s, T0 + 90, n=n, react=react, full=full); S = full[2:]; np.savez_compressed(f"{DIR}/full-{k}.npz", u=np.array([x[0] for x in S], "f4"), X=np.array([x[1] for x in S], "f4"), Y=np.array([x[2] for x in S], "f4")); return k
CASES = {"b0.2": (-.2, True), "b0.1": (-.1, True), "still": (-.1, False)}
if __name__ == "__main__":
    import sys
    J = [(f"b{abs(b)}-{s}", s, b, True, 300) for s in (225103, 225104, 225102) for b in (-.2, -.1)] if sys.argv[1:] == ["more"] else [(k, 225101, b, r, 300) for k, (b, r) in CASES.items()]
    with ProcessPoolExecutor(4) as ex: print(*ex.map(one, J))
