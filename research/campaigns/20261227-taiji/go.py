"""go.py run PLAN GROUP JOBS : 3D whites, untouched after t=0. In flat cuts of the box, are there places where + and - wrap round each other (ruler.py)? For every cut the same count in a field of the same spectrum with random phases (chance).
 law oil    : two materials that part (Cahn-Hilliard), no flow.       phi_t = lap(phi^3 - phi - lap phi)
 law oilflow: the same, the liquid is set in motion by it (model H).  + v.grad phi ; v_t = P[-v.grad v - phi grad mu] + nu lap v
 law beat   : a medium in which every place beats (complex Ginzburg-Landau) A_t = A + lap A - (1 + i c)|A|^2 A ; + / - = sign of Re A = first / second half of the beat. c = 0: no beat of its own, vortices only
 Put in: the law, even; tiny noise. Not put in: any shape, spiral or handedness."""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.fft import fftn, ifftn, rfftn, irfftn
from ruler import scan, surrogate
H = Path(__file__).resolve().parent
def grow(c):
    n, h, T, dt, ev = c["n"], c["h"], c["T"], c["dt"], c["every"]; g = np.random.default_rng(c["seed"]); q = 2 * np.pi * np.fft.fftfreq(n, h); law = c["law"]; N = round(T / dt); e = round(ev / dt)
    if law == "beat":
        k2 = q[:, None, None] ** 2 + q[None, :, None] ** 2 + q[None, None, :] ** 2; A = .01 * (g.normal(size=(n,) * 3) + 1j * g.normal(size=(n,) * 3)); E = np.exp(dt / 2 * (1 - k2)); cc = 1 + 1j * c["c"]
        for i in range(N + 1):
            if i % e == 0: yield i * dt, A.real.copy(), A.copy()
            A = ifftn(E * fftn(A)); a2 = abs(A) ** 2; A = A * np.exp(-1j * (cc.imag) * .5 * np.log1p(2 * dt * a2)) / np.sqrt(1 + 2 * dt * a2); A = ifftn(E * fftn(A))   # split step: both parts exact
    else:
        z = 2 * np.pi * np.fft.rfftfreq(n, h); ks = [q[:, None, None], q[None, :, None], z[None, None, :]]; k2 = sum(k * k for k in ks); ks = [np.where(abs(k) > np.pi / h - 1e-9, 0, k) for k in ks]; i2 = np.where(k2 > 0, 1 / np.where(k2 > 0, k2, 1), 0); cut = np.ones_like(k2, bool)
        for k in ks: cut &= abs(k) < 2 / 3 * np.pi / h
        sh = (n,) * 3; bt = lambda F: irfftn(F, sh); P = rfftn(.05 * g.normal(size=sh)); P[0, 0, 0] = 0; V = [np.zeros_like(P)] * 3; nu = c.get("nu", 1.); D = np.exp(-nu * k2 * dt)
        for i in range(N + 1):
            f = bt(P)
            if i % e == 0: yield i * dt, f.copy(), None if law == "oil" else float(np.sqrt(sum((bt(v) ** 2).mean() for v in V)))
            M = rfftn(f ** 3 - f) + k2 * P; adv = 0
            if law == "oilflow":
                v = [bt(x) for x in V]; df = [bt(1j * k * P) for k in ks]; mu = bt(M); adv = rfftn(sum(a * b for a, b in zip(v, df))) * cut; F = [rfftn(mu * d - sum(v[b] * bt(1j * ks[b] * V[a]) for b in range(3))) * cut for a, d in enumerate(df)]; s = sum(k * x for k, x in zip(ks, F)) * i2; V = [D * (V[a] + dt * (F[a] - ks[a] * s)) for a in range(3)]
            P = (P + dt * (-k2 * rfftn(f ** 3 - 3 * f) - adv)) / (1 + dt * (2 * k2 + k2 * k2))   # lap(f^3 - f): f^3 - 3f explicit, 2f implicit (stable splitting)
def one(a):
    k, c, d = a; t0 = time.time(); g = np.random.default_rng([c["seed"], 7]); O = []; n = c["n"]; keep = []
    with np.errstate(all="ignore"):
        for t, f, x in grow(c):
            if t < c["from"]: continue
            r = dict(t=round(t, 3), ok=bool(np.isfinite(f).all()), sd=float(f.std()), mean=float(f.mean()), extra=x if isinstance(x, float) else None, real=[], chance=[])
            for ax in range(3):
                for j in range(0, n, n // 8):
                    s = np.take(f, j, ax); r["real"] += [(ax, j, *q) for q in scan(s)]; r["chance"] += [(ax, j, *q) for q in scan(surrogate(s, g))]
            O.append(r); keep.append(f.astype("f2"))
    if os.environ.get("SAVE"): np.savez_compressed(Path(os.environ["SAVE"]) / f"{k}.npz", f=np.array(keep[-40:]))
    o = dict(case=k, params=c, frames=O, seconds=round(time.time() - t0)); (H / d / f"{k}.json").write_text(json.dumps(o)); return o
def say(o):
    F = o["frames"]; c = lambda r, w, k: sum(q[2] == k for q in r[w]); print(o["case"], o["seconds"], "s", "ok" if F[-1]["ok"] else "BROKEN", "sd %.2f" % F[-1]["sd"], "| taiji per frame, real:", [c(r, "real", "taiji") for r in F[::max(1, len(F) // 8)]], "chance:", [c(r, "chance", "taiji") for r in F[::max(1, len(F) // 8)]], "| halves", sum(c(r, "real", "halves") for r in F) // len(F), sum(c(r, "chance", "halves") for r in F) // len(F), flush=True)
if __name__ == "__main__":
    P = json.loads((H / sys.argv[2]).read_text()); (H / P["dir"]).mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[4])) as ex:
        for o in ex.map(one, [(k, c, P["dir"]) for k, c in P[sys.argv[3]].items() if not (H / P["dir"] / f"{k}.json").exists()]): say(o)
