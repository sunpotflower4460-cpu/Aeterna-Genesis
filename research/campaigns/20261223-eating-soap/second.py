"""second.py : the same law and the same white as eat.py (fed / still, no heat), solved with a second-order step (BDF2, the damping term acts only on the change of the change).
check:  python second.py DIR   compares both solvers over a range of steps -> second.json"""
import json, os, sys
import numpy as np
from scipy.fft import rfftn, irfftn
def grow2(out, white, mean, kd, T, every, seed, dt, order=2, n=48, h=.6, e1=2., e2=2., ti=.3):
    u = 1e-2 * np.random.default_rng(seed).normal(size=(n,) * 3); u += mean - u.mean(); kd = kd if white == "fed" else 0.
    k = 2 * np.pi * np.fft.fftfreq(n, h); a = np.meshgrid(k, k, 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(q * q for q in a); S = k2 * (k2 * k2 + 4 * k2 + 6); bt = lambda g: irfftn(g, u.shape); U = rfftn(u); Uo = Go = None; F, E = [], []; first = 0; ck = out + ".ck.npz"
    if os.path.exists(ck): z = np.load(ck); first, U, Uo, Go, F, E = int(z["s"]), z["U"], z["Uo"], z["Go"], list(z["F"]), z["E"].tolist(); u = bt(U)
    for s in range(first, round(T / dt) + 1):
        if s > first and s % round(100 / dt) == 0: np.savez(ck[:-4] + "n.npz", s=s, U=U, Uo=Uo if Uo is not None else 0, Go=Go if Go is not None else 0, F=F, E=E); os.replace(ck[:-4] + "n.npz", ck)
        W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; lu = bt(-k2 * U); w = lu - W1
        if s % round(every / dt) == 0: F.append(np.clip(100 * (u + 1), 0, 255).astype("u1")); E.append([round(s * dt, 6), float(u.mean()), float((w * w).mean() / 2 + e1 / 2 * (u * lu).mean() - e2 * ((u * u - 1) ** 2 / 4 + ti * (u - u ** 3 / 3)).mean())])
        G = -k2 * rfftn(bt(-k2 * rfftn(w)) - W2 * w + e1 * lu - e2 * W1) - kd * U; G[0, 0, 0] = 0
        if order == 1 or Uo is None: N = (U * (1 + dt * S) + dt * G) / (1 + dt * S)
        else: N = (4 * U - Uo + 2 * dt * (2 * G - Go + S * (2 * U - Uo))) / (3 + 2 * dt * S)
        Uo, Go, U = U, G, N; u = bt(U)
    np.array(F).tofile(out + ".core"); np.save(out + ".npy", u)
    if os.path.exists(ck): os.remove(ck)
    return np.array(F), E
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    D = sys.argv[1]; J = [(1, .00625), (1, .0125), (2, .0125), (2, .025), (1, .025), (2, .05), (1, .05)]
    with ProcessPoolExecutor(4) as ex: R = [f.result() for f in [ex.submit(grow2, f"{D}/o{o}-{d}", "still", -.9, .01, 100, 5, 224609, d, o) for o, d in J]]
    r = [dict(order=o, dt=d, energy={t: e for t, _, e in E if t in (20, 40, 60, 80, 100)}, pieces_cells=int((F[-1] > 100).sum()), off_from_finest_order2=float(np.sqrt(((np.load(f"{D}/o{o}-{d}.npy") - np.load(f"{D}/o2-0.0125.npy")) ** 2).mean()))) for (o, d), (F, E) in zip(J, R)]
    json.dump(r, open("second.json", "w"), indent=1); [print(x) for x in r]
