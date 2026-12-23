"""Soap and a rhythm that act on each other, from ONE energy; even white; nothing is touched after t = 0.
  E  = soap energy(u) + (b/r) * mean[ D |grad p|^2 - r (u - uc) |p|^2 + r |p|^4 / 2 ]
  p_t = r (u - uc - |p|^2) p + D lap p + heat          (downhill in E for p, as in ring-memory)
  u_t = lap( soap mu - b |p|^2 )                       (downhill in E for u, amount of soap kept)
b = how strongly the rhythm pushes back; b = 0 is ring-memory. The push knows nothing of rings or twists: it only draws soap to where the rhythm is strong.
All of it only runs downhill (apart from the heat), so no lasting beat can come out of this law.
python push.py check            energy only falls (no heat), amount kept
python push.py OUT mean b seed T [D] [seed of the heat]     pilot"""
import json, os, pickle, sys, time
from pathlib import Path
import numpy as np
from scipy.fft import rfftn, irfftn, fftn, ifftn
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "20261223-ring-memory"))
import run as rm, ring  # rm = ring-memory/run.py; must come before ring changes the path


def grow(out, mean, b, seed, T, D=.01875, r=.05, heat=1e-4, uc=-.7, hseed=0, every=20, n=48, h=.6, dt=.05, e1=2., e2=2., ti=.3, m=4, p0=0., energy=None):
    u = 1e-2 * np.random.default_rng(seed).normal(size=(n,) * 3); u += mean - u.mean(); g = np.random.default_rng([seed, 4, hseed]); k = 2 * np.pi * np.fft.fftfreq(n, h); a = np.meshgrid(k, k, 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(q * q for q in a); f2 = sum(q * q for q in np.meshgrid(k, k, k, indexing="ij")); S = k2 * (k2 * k2 + 4 * k2 + 6); bt = lambda x: irfftn(x, u.shape); z = lambda: g.normal(size=u.shape) + 1j * g.normal(size=u.shape); U = rfftn(u); Uo = Go = None; dp = m * dt; amp = np.sqrt(heat * dp / h ** 3); p = p0 * z(); F, P = [], []; first, ck = 0, out + ".ck"
    if os.path.exists(ck): first, U, Uo, Go, p, F, P, st = pickle.load(open(ck, "rb")); u = bt(U); g.bit_generator.state = st
    for s in range(first, round(T / dt) + 1):
        if s > first and s % round(200 / dt) == 0: pickle.dump((s, U, Uo, Go, p, F, P, g.bit_generator.state), open(ck + "n", "wb")); os.replace(ck + "n", ck)
        if s % round(every / dt) == 0: F.append(np.clip(100 * (u + 1), 0, 255).astype("u1")); P.append(p.astype("c8"))
        W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; lu = bt(-k2 * U); w = lu - W1; a2 = abs(p) ** 2
        if energy is not None and s % 20 == 0: energy.append((s * dt, float((w * w).mean() / 2 + e1 / 2 * (u * lu).mean() - e2 * ((u * u - 1) ** 2 / 4 + ti * (u - u ** 3 / 3)).mean() + b / r * (D * (p.conj() * ifftn(f2 * fftn(p))).real - r * (u - uc) * a2 + r * a2 * a2 / 2).mean()), float(u.mean()), float(a2.mean())))
        if s % m == 0: p = ifftn(fftn(p + dp * r * (u - uc - a2) * p + (amp * z() if heat else 0)) / (1 + dp * D * f2)); a2 = abs(p) ** 2
        G = -k2 * rfftn(bt(-k2 * rfftn(w)) - W2 * w + e1 * lu - e2 * W1 - b * a2); G[0, 0, 0] = 0
        N = (U * (1 + dt * S) + dt * G) / (1 + dt * S) if Uo is None else (4 * U - Uo + 2 * dt * (2 * G - Go + S * (2 * U - Uo))) / (3 + 2 * dt * S); Uo, Go, U = U, G, N; u = bt(U)
    np.array(F).tofile(out + ".core"); np.save(out + ".last.npy", p.astype("c8"))
    if os.path.exists(ck): os.remove(ck)
    return np.array(F), P


def size(m, h=None):
    """big radius (mean distance of the stuff from the middle, in the flat plane) and thickness of the tube (from the volume), lengths of the law"""
    h = h or 28.8 / m.shape[0]; v = np.argwhere(m); n = m.shape[0]; c = np.angle(np.exp(2j * np.pi * v / n).mean(0)) * n / 2 / np.pi; x = (v - c + n / 2) % n - n / 2; x = x - x.mean(0); ax = np.linalg.svd(x, full_matrices=False)[2]; R = np.hypot(x @ ax[0], x @ ax[1]).mean() * h; return round(float(R), 3), round(float(np.sqrt(len(v) * h ** 3 / (2 * np.pi ** 2 * R))), 3)


def rings(F, P, t, ev=20):
    """every one-hole piece now: cells, plain, turns, agreement, strength, big radius, thickness"""
    f, p = F[t // ev], P[t // ev]; o = []
    for q in ring.tori.shape.report(f > 100, 20):
        if q["handles"] == 1 and not ring.tori.wraps(q["mask"]): k = ring.twist(q["mask"], p); o.append((int(q["cells"]), bool(ring.donut.ends(q["mask"]) == 1), None if k[0] is None else abs(k[0]), k[1], round(float(abs(p[q["mask"]]).mean()), 2), *size(q["mask"])))
    return o


if __name__ == "__main__":
    if sys.argv[1] == "check":
        for b in (.3, 1.):
            E = []; grow("/tmp/claude-0/s/151913330947/scratchpad/pcheck", -.8, b, 1, 200, heat=0., p0=.1, n=24, energy=E); e = np.array(E); d = np.diff(e[:, 1]); print("b", b, "energy", e[0, 1], "->", e[-1, 1], "rises", int((d > 0).sum()), "largest rise", d.max(), "amount moved", np.ptp(e[:, 2]), "rhythm", e[0, 3], e[-1, 3])
    else:
        o, mean, b, seed, T, *x = sys.argv[1:]; t0 = time.time(); F, P = grow(o, float(mean), float(b), int(seed), float(T), **({"D": float(x[0])} if x else {}), hseed=int(x[1]) if len(x) > 1 else 0); T = int(float(T)); print(Path(o).name, "mean", mean, "b", b, "seed", seed, f"{time.time() - t0:.0f}s", "fill", [round(float((f > 100).mean()), 3) for f in F[::5]], "pieces", [len(ring.tori.shape.report(F[t // 20] > 100, 20)) for t in (100, 200, T)]); [print("   t", t, rings(F, P, t)) for t in (100, 200, 300, T)]
