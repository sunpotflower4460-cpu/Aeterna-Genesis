"""placed.py : TEST OF THE PROGRAM ONLY, not a white: a ring of light PLACED by hand as in Veretenov et al. 2018 (a round spot with a phase turn, carried round a circle, with m turns along it). Does this law let such a ring live at all?"""
from go import *
def one(a):
    g, d, R, w, l, m = a; n, L = 64, 48.; x = (np.arange(n) - n / 2) * L / n; X, Y, Z = np.meshgrid(x, x, x, indexing="ij"); rh = np.hypot(X, Y) - R; r2 = rh ** 2 + Z ** 2; E = 3.4 * np.exp(-r2 / w ** 2) * ((rh + 1j * Z) / w * 1.6) ** l * np.exp(1j * m * np.arctan2(Y, X)); O = grow({**LAW, "g0": g, "d": d, "S0": 0.}, 1, 400, n=n, L=L, every=40, E0=E); return a, [(round(float(o[0].mean()), 3), lumps(o[0], 1.)[:3]) for o in O]
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(one, [(g, .06, R, 5., l, m) for g in (2.11, 2.125) for R, l, m in ((9., 1, 1), (9., 1, 0), (9., 0, 1), (7., 1, 1))]): print(*r, flush=True)
