"""Soap in which a rhythm can be born, from an even white; nothing is touched after the start.
  u    soap field, the law of sparse-soap / eating-soap, solved as in eating-soap/second.py (second-order step)
  p    rhythm: a complex number at each place (size = strength, angle = phase, in the frame that turns with its own even beat)
       p_t = r (u - uc - |p|^2) p + D lap p + heat      grows where u > uc, dies in water and in the even white (u < uc); heat = even random stirring from t = 0
  The soap acts on the rhythm; the rhythm does not act on the soap (left out: this law cannot show memory holding up the form).
Placed: both laws, r, D, heat. Not placed: any ring, any twist. Knob, set before the breaking: r (quick or slow rhythm) at the same D / r.
twist(mask, p): whole turns of the phase once round the hole. python ring.py = self test;  python ring.py OUT mean r D heat T seed uc = pilot"""
import os
import pickle
import sys
from collections import deque
from pathlib import Path
import numpy as np
from scipy.fft import rfftn, irfftn, fftn, ifftn
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "20261222-sparse-soap"))
import donut
tori = donut.tori


def twist(mask, p):
    """(turns, share of loops that agree). Loops once round the hole are found with the angle about the middle of the ring, seen along its flat side."""
    n = mask.shape[0]; v = np.argwhere(mask); id_ = {tuple(x): i for i, x in enumerate(v)}; N = len(v); pos = np.zeros((N, 3)); par = np.full(N, -1); par[0] = 0; q = deque([0]); nb = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1)]; edges = []; order = []
    while q:
        i = q.popleft(); order.append(i)
        for d in nb:
            j = id_.get(tuple((v[i] + d) % n))
            if j is None: continue
            if par[j] < 0: par[j] = i; pos[j] = pos[i] + d; q.append(j)
            elif par[i] != j and i < j: edges.append((i, j))
    c = pos - pos.mean(0); ax = np.linalg.svd(c, full_matrices=False)[2]; a = np.arctan2(c @ ax[1], c @ ax[0]); b = np.angle(p[tuple(v.T)]); w = lambda x: (x + np.pi) % (2 * np.pi) - np.pi; A, B = a.copy(), b.copy()
    for i in order[1:]: A[i] = A[par[i]] + w(a[i] - a[par[i]]); B[i] = B[par[i]] + w(b[i] - b[par[i]])
    t = [(round((A[i] + w(a[j] - a[i]) - A[j]) / 2 / np.pi), round((B[i] + w(b[j] - b[i]) - B[j]) / 2 / np.pi)) for i, j in edges]; t = [y * x for x, y in t if abs(x) == 1]
    if not t: return None, 0.
    k, m = np.unique(t, return_counts=True); return int(k[m.argmax()]), round(float(m.max() / m.sum()), 3)


def grow(out, mean, r, D, heat, T, every, seed, uc=0., stop=None, n=48, h=.6, dt=.05, e1=2., e2=2., ti=.3):
    u = 1e-2 * np.random.default_rng(seed).normal(size=(n,) * 3); u += mean - u.mean(); g = np.random.default_rng([seed, 2]); k = 2 * np.pi * np.fft.fftfreq(n, h); a = np.meshgrid(k, k, 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(q * q for q in a); f2 = sum(q * q for q in np.meshgrid(k, k, k, indexing="ij")); S = k2 * (k2 * k2 + 4 * k2 + 6); bt = lambda x: irfftn(x, u.shape); U = rfftn(u); Uo = Go = None; amp = np.sqrt(heat * dt / h ** 3); z = lambda: g.normal(size=u.shape) + 1j * g.normal(size=u.shape); p = np.zeros(u.shape, complex); F, P = [], []
    first, ck = 0, out + ".ck"
    if os.path.exists(ck): first, U, Uo, Go, p, F, P, st = pickle.load(open(ck, "rb")); u = bt(U); g.bit_generator.state = st
    for s in range(first, round(T / dt) + 1):
        if s > first and s % round(100 / dt) == 0: pickle.dump((s, U, Uo, Go, p, F, P, g.bit_generator.state), open(ck + "n", "wb")); os.replace(ck + "n", ck)
        if s == stop: return None
        if s % round(every / dt) == 0: F.append(np.clip(100 * (u + 1), 0, 255).astype("u1")); P.append(p.astype("c8"))
        W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; lu = bt(-k2 * U); w = lu - W1; G = -k2 * rfftn(bt(-k2 * rfftn(w)) - W2 * w + e1 * lu - e2 * W1); G[0, 0, 0] = 0
        p = ifftn(fftn(p + dt * r * (u - uc - abs(p) ** 2) * p + amp * z()) / (1 + dt * D * f2))
        N = (U * (1 + dt * S) + dt * G) / (1 + dt * S) if Uo is None else (4 * U - Uo + 2 * dt * (2 * G - Go + S * (2 * U - Uo))) / (3 + 2 * dt * S); Uo, Go, U = U, G, N; u = bt(U)
    F, P = np.array(F), np.array(P); F.tofile(out + ".core"); np.save(out + ".phase.npy", P[::5])                      # phase kept on disk at every 5th frame
    if os.path.exists(ck): os.remove(ck)
    return F, P


def look(f, p):
    """every one-hole piece now: size, plain or not, twist, agreement, mean strength of the rhythm, evenness of the phase step along it"""
    return [dict(cells=int(q["cells"]), plain=bool(donut.ends(q["mask"]) == 1), twist=(t := twist(q["mask"], p))[0], agree=t[1], strength=round(float(abs(p[q["mask"]]).mean()), 3)) for q in tori.shape.report(f > 100, 20) if q["handles"] == 1 and not tori.wraps(q["mask"])]


if __name__ == "__main__":
    if len(sys.argv) == 1:
        x = np.stack(np.meshgrid(*[np.arange(48) - 24.] * 3, indexing="ij")); ok = 0; g = np.random.default_rng(0)
        for m in range(-3, 4):
            R = np.linalg.qr(g.normal(size=(3, 3)))[0]; X = np.tensordot(R, x, 1); ph = np.arctan2(X[1], X[0]); M = (np.hypot(X[0], X[1]) - 8) ** 2 + X[2] ** 2 < 9; sh = tuple(g.integers(0, 48, 3)); p = np.exp(1j * (m * ph + .4 * np.sin(2 * ph) + .3 * X[2])) + .15 * (g.normal(size=ph.shape) + 1j * g.normal(size=ph.shape)); t = twist(np.roll(M, sh, (0, 1, 2)), np.roll(p, sh, (0, 1, 2))); ok += abs(t[0]) == abs(m); print("put", m, "read", t)
        print("size of the twist right", ok, "of 7")
    else:
        o, *a = sys.argv[1:]; mean, r, D, heat, T = map(float, a[:5]); F, P = grow(o, mean, r, D, heat, T, 20, int(a[5]), float(a[6])); [print(Path(o).name, t, [(q["cells"], q["plain"], q["twist"], q["agree"], q["strength"]) for q in look(F[t // 20], P[t // 20])]) for t in (60, 100, 160, 240, 340, int(T))]
