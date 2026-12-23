"""scan.py : several rhythms, each with its own reach (D) and its own heat noise, grown in the SAME soap box. The rhythm does not act on the soap, so they cannot disturb each other.
Slow rhythm (r = .05) is stepped every 4th soap step (0.2). Untouched after t = 0.   python scan.py OUT mean T seed D1 D2 ... = pilot"""
import json, os, pickle, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.fft import rfftn, irfftn, fftn, ifftn
import run, ring  # run first
H = Path(__file__).resolve().parent


def grow(out, mean, T, seed, Ds, r=.05, heat=1e-4, uc=-.7, every=20, n=48, h=.6, dt=.05, e1=2., e2=2., ti=.3, m=4):
    u = 1e-2 * np.random.default_rng(seed).normal(size=(n,) * 3); u += mean - u.mean(); g = np.random.default_rng([seed, 3]); k = 2 * np.pi * np.fft.fftfreq(n, h); a = np.meshgrid(k, k, 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(q * q for q in a); f2 = sum(q * q for q in np.meshgrid(k, k, k, indexing="ij")); S = k2 * (k2 * k2 + 4 * k2 + 6); bt = lambda x: irfftn(x, u.shape); U = rfftn(u); Uo = Go = None; dp = m * dt; amp = np.sqrt(heat * dp / h ** 3); ps = np.zeros((len(Ds),) + u.shape, complex); F, P = [], []; first, ck = 0, out + ".ck"
    if os.path.exists(ck): first, U, Uo, Go, ps, F, P, st = pickle.load(open(ck, "rb")); u = bt(U); g.bit_generator.state = st
    for s in range(first, round(T / dt) + 1):
        if s > first and s % round(200 / dt) == 0: pickle.dump((s, U, Uo, Go, ps, F, P, g.bit_generator.state), open(ck + "n", "wb")); os.replace(ck + "n", ck)
        if s % round(every / dt) == 0: F.append(np.clip(100 * (u + 1), 0, 255).astype("u1")); P.append(ps.astype("c8") if s % round(100 / dt) == 0 else None)
        if s % m == 0:
            for i, D in enumerate(Ds): p = ps[i]; ps[i] = ifftn(fftn(p + dp * r * (u - uc - abs(p) ** 2) * p + amp * (g.normal(size=u.shape) + 1j * g.normal(size=u.shape))) / (1 + dp * D * f2))
        W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; lu = bt(-k2 * U); w = lu - W1; G = -k2 * rfftn(bt(-k2 * rfftn(w)) - W2 * w + e1 * lu - e2 * W1); G[0, 0, 0] = 0
        N = (U * (1 + dt * S) + dt * G) / (1 + dt * S) if Uo is None else (4 * U - Uo + 2 * dt * (2 * G - Go + S * (2 * U - Uo))) / (3 + 2 * dt * S); Uo, Go, U = U, G, N; u = bt(U)
    if os.path.exists(ck): os.remove(ck)
    return np.array(F), P


def one(a):
    k, c, D = a; t0 = time.time(); F, P = grow(f"{D}/{k}", c["mean"], c["T"], c["seed"], c["Ds"], n=c.get("n", 48), h=c.get("h", .6)); F.tofile(f"{D}/{k}.core"); np.save(f"{D}/{k}.last.npy", P[-1])
    r = dict(case=k, params=c, rhythms=[dict(D=d, donuts=run.read(F, [None if p is None else p[i] for p in P], 20, born=c["born"]), strength=[round(float(abs(p[i][f > 100]).mean()), 3) if (f > 100).any() else None for f, p in zip(F, P) if p is not None]) for i, d in enumerate(c["Ds"])], seconds=round(time.time() - t0)); return r


if __name__ == "__main__":
    o, mean, T, seed, *Ds = sys.argv[1:]; r = one((Path(o).name, dict(mean=float(mean), T=float(T), seed=int(seed), Ds=[float(d) for d in Ds], born=int(float(T)) - 100), str(Path(o).parent))); [print(o[-8:], r["seconds"], q["D"], [(d["twist_born"], d["twist_kept"], [(l["twist"], l["agree"], l["strength"]) for l in d["log"]]) for d in q["donuts"]], q["strength"]) for q in r["rhythms"]]
