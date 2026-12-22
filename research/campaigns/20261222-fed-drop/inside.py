"""EXPLORATION after the registered runs: what moves inside the ring? fed30 (seed 224101) again, stopped at four times to
get both complex fields.   python inside.py DIR  (runs what is missing, then reads and draws analysis/inside.png)"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "20261222-filled-rings"))
import fields  # noqa: E402
c = json.loads((HERE / "PLAN.json").read_text())["cases"]["fed30-s224101"]
N, D, TS = c["N"], Path(sys.argv[1]), (120, 180, 220, 260)


def go(T):
    o = D / f"t{T}"
    if not Path(f"{o}.final").exists():
        subprocess.run([EXE, str(D / "i"), str(o), *map(str, (N, N, N, c["dt"], .2, c["W"], 1e9, 20, T, 20, 2, fields.G, 0, 1, c["gamma2"], c["m2"], 0, 1e9))], check=True, env={**os.environ, "OMP_NUM_THREADS": "1"})


def lines(path):
    """closed vortex lines of fluid 1 in the last saved frame: (points, winding through the box)"""
    b, i, out = open(path, "rb").read(), 0, []
    while i < len(b):
        n = int(np.frombuffer(b, "i4", 1, i + 4)[0]); i += 12; out = []
        for _ in range(n):
            h = np.frombuffer(b, "i4", 5, i); out.append((np.frombuffer(b, "f4", 3 * h[0], i + 20).reshape(-1, 3), h)); i += 20 + 12 * h[0]
    return out


def read(T):
    p, q = np.fromfile(D / f"t{T}.final", complex).reshape(2, N, N, N)
    A = np.genfromtxt(D / f"t{T}.csv", delimiter=",", names=True)["A"][-1]
    r2 = np.abs(q) ** 2
    cm = [(np.angle((r2 * np.exp(2j * np.pi * np.arange(N) / N).reshape([-1 if a == b else 1 for b in range(3)])).sum()) / 2 / np.pi * N) % N for a in range(3)]
    x = [((np.arange(N) - m + N / 2) % N - N / 2).reshape([-1 if a == b else 1 for b in range(3)]) for a, m in enumerate(cm)]
    R = np.hypot(x[0], x[1]) + 0 * x[2]; Z = x[2] + 0 * R

    def current(f):  # centred mass current; along z the pressure-gradient phase A is taken off
        g = [np.imag(np.conj(f) * (np.roll(f, -1, a) - np.roll(f, 1, a))) / 2 for a in (0, 1)]
        g.append(np.imag(np.conj(f) * (np.roll(f, -1, 2) * np.exp(-1j * A) - np.roll(f, 1, 2) * np.exp(1j * A))) / 2)
        e = np.maximum(R, .5)
        return (g[0] * x[0] + g[1] * x[1]) / e, (g[1] * x[0] - g[0] * x[1]) / e, g[2]
    J, K, r1 = current(q), current(p), np.abs(p) ** 2
    nr, z0 = N // 2, N // 2
    idx = (np.minimum(R.astype(int), nr) * N + (np.floor(Z).astype(int) + z0) % N).ravel()
    mean = lambda f: np.bincount(idx, (f + 0 * R).ravel(), (nr + 1) * N).reshape(nr + 1, N)[:nr] / np.maximum(np.bincount(idx, minlength=(nr + 1) * N).reshape(nr + 1, N)[:nr], 1)
    m = dict(r2=mean(r2), r1=mean(r1), J=[mean(j) for j in J], K=[mean(k) for k in K])
    lab = "ring" if T > 170 else "drop"
    outer = R > (8 if T > 170 else -1)                         # the ring without the ball in its middle
    w = r2 * outer; M = w.sum()
    vz, vr, vt = (J[2] * outer).sum() / M, (J[0] * outer).sum() / M, (J[1] * outer).sum() / M
    ring = dict(t=T, part=lab, amount=round(M), radius=(w * R).sum() / M, v_wind=vz, v_out=vr, v_along_ring=vt, rms_along_ring=float(np.sqrt((J[1] ** 2 / np.maximum(r2, 1e-9) * outer * (r2 > .3)).sum() / (w * (r2 > .3)).sum())),
                v_ball=float((J[2] * ~outer).sum() / max((r2 * ~outer).sum(), 1e-9)) if T > 170 else None)
    if T > 170:                                                # phase of fluid 2 once around the ring, on its densest circle
        a0, z1 = np.unravel_index((m["r2"][8:]).argmax(), m["r2"][8:].shape); a0 += 8.5
        th = np.linspace(0, 2 * np.pi, 721)
        from scipy.ndimage import map_coordinates
        xyz = [cm[0] + a0 * np.cos(th), cm[1] + a0 * np.sin(th), np.full(721, cm[2] + z1 - z0 + .5)]
        f = map_coordinates(q.real, xyz, order=1, mode="grid-wrap") + 1j * map_coordinates(q.imag, xyz, order=1, mode="grid-wrap")
        ring["winding_along_ring"] = int(round(np.angle(f[1:] / f[:-1]).sum() / 2 / np.pi)); ring["min_density_on_circle"] = float((abs(f) ** 2).min())
    L = lines(D / f"t{T}.lines")
    big = [(P, h) for P, h in L if len(P) >= 30]
    ring["vortex_lines_fluid1"] = [dict(points=len(P), closed=bool(h[1]), through_box=[int(v) for v in h[2:]], radius=float(np.hypot((P[:, 0] - cm[0] + N / 2) % N - N / 2, (P[:, 1] - cm[1] + N / 2) % N - N / 2).mean()), dz=float(((P[:, 2] - cm[2] + N / 2) % N - N / 2).mean())) for P, h in big]
    return ring, m


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True); EXE = str(Path(tempfile.mkdtemp()) / "solver")
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fno-finite-math-only", "-fopenmp", str(HERE / "solver.c"), "-o", EXE, "-lm"], check=True)
    np.stack(fields.drop(N, c["amount"], seed=c["seed"])).astype(complex).tofile(D / "i")
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(go, TS))
    out = []
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 4, figsize=(15, 4.3), facecolor="#0b0e14")
    for x, T in zip(ax, TS):
        o, m = read(T); out.append(o); print(json.dumps(o))
        s = slice(N // 2 - 22, N // 2 + 30); nr = 48
        x.imshow(m["r2"][:nr, s], cmap="magma", vmin=0, vmax=1.2, origin="lower", extent=(-22, 30, 0, nr))
        for J, rho, col in ((m["K"], m["r1"], "#5fb4ff"), (m["J"], m["r2"], "#ffffff")):
            k = 3; r, z = np.mgrid[1:nr:k, 0:52:k]; d = rho[:nr, s][r, z]; ok = d > .3
            u = J[2][:nr, s][r, z] / np.maximum(d, .3) - o["v_wind"]; v = J[0][:nr, s][r, z] / np.maximum(d, .3)
            x.quiver((z - 21.5)[ok], (r + .5)[ok], u[ok], v[ok], color=col, scale=9, width=.004)
        x.set_title(f"t = {T}", color="w"); x.set_xlabel("along the wind", color="w"); x.tick_params(colors="w")
    ax[0].set_ylabel("distance from the axis", color="w")
    fig.tight_layout(); fig.savefig(HERE / "analysis/inside.png", dpi=110, facecolor=fig.get_facecolor())
    (HERE / "analysis/inside.json").write_text(json.dumps(out, indent=1))
