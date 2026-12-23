"""Soap that is made from food and falls apart, the same everywhere, from an even white. Nothing is touched after the start.
  u     soap field (soap amount c = (u - U0)/2, no soap at u = U0 = -1.3)
  u_t = div grad mu(soap law of sparse-soap) + 2 (kp f - kd c)   + optional heat noise div(sqrt(2 eps) xi), on from t = 0
  f_t = supply - kp f          food -> soap -> waste, both one-molecule steps. Food is even at the start and nothing in its law depends on place, so it stays even: f(t) is one number.
Whites (same noise seed): fed  = food keeps coming, starts in balance (kp f = kd c)      once = the same food at the start, none comes
                          none = no food at all                                          still = no making, no falling apart (the old soap white)"""
import os
import pickle
import sys
from pathlib import Path
import numpy as np
from scipy.fft import rfftn, irfftn
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "20261222-sparse-soap"))
import donut  # noqa: E402,F401
U0 = -1.3


def grow(out, white, mean, kd, kp, T, every, seed, eps=0., n=48, h=.6, dt=.05, dim=3, e1=2., e2=2., ti=.3, stop=None):
    u = 1e-2 * np.random.default_rng(seed).normal(size=(n,) * dim); u += mean - u.mean(); rng = np.random.default_rng([seed, 1]); c0 = (mean - U0) / 2; f = 0. if white in ("none", "still") else kd * c0 / kp; supply = kd * c0 if white == "fed" else 0.
    if white == "still": kd = kp = 0.
    k = 2 * np.pi * np.fft.fftfreq(n, h); ks = np.meshgrid(*[k] * (dim - 1), 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(q * q for q in ks); kn = np.sqrt(k2); bt = lambda g: irfftn(g, u.shape); U = rfftn(u); S = k2 * (k2 * k2 + 4 * k2 + 6); F, E = [], []; z = (0,) * dim; N = u.size
    first, ck = 0, out + ".ck"                                            # a computer restart must not lose a run: the full state is kept now and then
    if os.path.exists(ck): first, U, u, f, F, E, st = pickle.load(open(ck, "rb")); rng.bit_generator.state = st
    for s in range(first, round(T / dt) + 1):
        if s > first and s % round(100 / dt) == 0: pickle.dump((s, U, u, f, F, E, rng.bit_generator.state), open(ck + "n", "wb")); os.replace(ck + "n", ck)
        if s == stop: return None
        W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; lu = bt(-k2 * U); w = lu - W1
        if s % round(every / dt) == 0:
            if not np.isfinite(u).all(): break
            F.append(np.clip(100 * (u + 1), 0, 255).astype("u1")); E.append([round(s * dt, 6), float(u.mean()), float(f), float(u.min()), float(np.median(u)), float((w * w).mean() / 2 + e1 / 2 * (u * lu).mean() - e2 * ((u * u - 1) ** 2 / 4 + ti * (u - u ** 3 / 3)).mean())])
        mu = bt(-k2 * rfftn(w)) - W2 * w + e1 * lu - e2 * W1; G = -k2 * rfftn(mu) - kd * U; G[z] += N * (2 * kp * f + kd * U0)
        if eps: G += kn * rfftn(rng.normal(size=u.shape)) * np.sqrt(2 * eps / h ** dim / dt)                 # same spectrum as div of three noises
        U = (U * (1 + dt * S) + dt * G) / (1 + dt * S); f += dt * (supply - kp * f); u = bt(U)
    F = np.array(F); F.tofile(out + ".core"); np.save(out + ".npy", u)
    if os.path.exists(ck): os.remove(ck)
    return F, E


if __name__ == "__main__":                                                 # pilots: OUT white mean kd kp T every seed eps
    out, white, *a = sys.argv[1:]; F, E = grow(out, white, *map(float, a[:5]), int(a[5]), float(a[6])); q = donut.tori.follow(F, float(a[4])); ev = float(a[4])
    print(Path(out).name, "mean", [round(E[i][1], 3) for i in (0, len(E) // 2, -1)], "min u", round(min(e[3] for e in E), 3), "fill", [round(float((x > 100).mean()), 3) for x in F[::max(1, len(F) // 6)]], "plain", [(round(i * ev), sum(d["ends"] == 1 for d in donut.donuts(F[i]))) for i in range(0, len(F), max(1, len(F) // 6))], "pieces", q["pieces"][-1], [(t["t0"], t["t1"], t["cells"][0], t["cells"][-1]) for t in q["tracks"][:4]], flush=True)
