"""Data for the 3D viewer, from the registered cases run again (display only; nothing is fitted or drawn by hand).
python export.py DIR   ->  data/{fed,none,calm}-{a,b}.png, data/meta.json
Each frame (every 4 time units): means round the axis, on (distance from axis, position along the wind), of the drop's density
and both fluids' velocities; plus the outer fluid's vortex line at 48 angles. a = density, v1r, v1z; b = v2r, v2z, density of fluid 1."""
import json, os, struct, subprocess, sys, tempfile, zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "20261222-filled-rings"))
import fields  # noqa: E402
D, NZ, NR, COLS = Path(sys.argv[1]), 128, 64, 10
P = json.loads((HERE.parent / "PLAN.json").read_text())["cases"]; Q = json.loads((HERE.parent / "box128/PLAN.json").read_text())["cases"]
CASES = dict(fed=dict(Q["fed128-s224201"], T=336), none=dict(Q["none128-s224201"], T=324), calm=dict(P["calm30-s224101"], T=320))


def png(path, a):
    h, w, _c = a.shape
    ch = lambda k, b: struct.pack(">I", len(b)) + k + b + struct.pack(">I", zlib.crc32(k + b))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(b"".join(b"\0" + r.tobytes() for r in a), 9)) + ch(b"IEND", b""))


def all_lines(path):
    b, i, F = open(path, "rb").read(), 0, []
    while i < len(b):
        n = int(np.frombuffer(b, "i4", 1, i + 4)[0]); i += 12; L = []
        for _k in range(n):
            h = np.frombuffer(b, "i4", 5, i); L.append(np.frombuffer(b, "f4", 3 * h[0], i + 20).reshape(-1, 3)); i += 20 + 12 * h[0]
        F.append(L)
    return F


def run(k):
    c, o = CASES[k], D / k
    if (D / f"{k}.final").exists():
        return
    N = c["N"]; np.stack(fields.drop(N, c["amount"], seed=c["seed"])).astype(complex).tofile(D / f"{k}.i")
    subprocess.run([EXE, str(D / f"{k}.i"), str(o), *map(str, (N, N, N, c["dt"], .2, c["W"], 1e9, 20, c["T"], 4, 2, fields.G, 4, 1, c["gamma2"], c["m2"], 0, 1e9))], check=True, env={**os.environ, "OMP_NUM_THREADS": "2" if k == "fed" else "1"})


def export(k):
    c = CASES[k]; N = c["N"]; F = np.memmap(D / f"{k}.rho", "c8", "r").reshape(-1, 2, N, N, N)
    As = np.genfromtxt(D / f"{k}.csv", delimiter=",", names=True); L = all_lines(D / f"{k}.lines"); nf = len(F)
    rows = -(-nf // COLS); a = np.zeros((rows * NR, COLS * NZ, 3), "u1"); b = a.copy(); a[..., 1:] = 128; b[..., :2] = 128
    g = np.arange(N); meta = []; prev = None; unwrap = 0.; uneven = []; at = [N / 2] * 3
    enc = lambda v: np.clip(np.round(128 + v * 84), 0, 255).astype("u1")          # +-1.5
    for n in range(nf):
        p, q = np.array(F[n]); r2, r1, A = np.abs(q) ** 2, np.abs(p) ** 2, As["A"][n]
        # centre of mass measured from the last centre: a phase average flips to the far side once a ring is wider than 0.38 N
        def cen(w, ax):
            m, c0 = w.sum(tuple(i for i in range(3) if i != ax)), at[ax]
            for _k in range(4): c0 = c0 + (((g - c0 + N / 2) % N - N / 2) * m).sum() / m.sum()
            at[ax] = c0 % N; return at[ax]
        cx, cy = cen(r2, 0), cen(r2, 1)
        X = (g - cx + N / 2) % N - N / 2; Y = (g - cy + N / 2) % N - N / 2; R = np.hypot(X[:, None], Y[None, :])
        w = r2 * (R > 8)[:, :, None] if n * 4 >= 168 and k == "fed" else r2       # follow the ring once it has left the ball
        cz = cen(w, 2)
        if prev is not None: unwrap += (cz - prev + N / 2) % N - N / 2
        prev = cz; s = int(round(cz)); r2, r1, p, q = (np.roll(f, N // 2 - s, 2) for f in (r2, r1, p, q))  # the followed piece sits at N/2
        e = np.maximum(R, .5)[:, :, None]

        def vel(f, d):
            j = [np.imag(np.conj(f) * (np.roll(f, -1, i) - np.roll(f, 1, i))) / 2 for i in (0, 1)]
            jz = np.imag(np.conj(f) * (np.roll(f, -1, 2) * np.exp(-1j * A) - np.roll(f, 1, 2) * np.exp(1j * A))) / 2
            return mean((j[0] * X[:, None, None] + j[1] * Y[None, :, None]) / e), mean(jz)
        wr, i0 = np.minimum(R, NR + 1), np.floor(np.minimum(R, NR + 1)).astype(int); fr = (wr - i0)  # linear weights on r = 0..63
        W0 = [np.bincount(i0.ravel() + d, (fr if d else 1 - fr).ravel(), NR + 3) for d in (0, 1)]; norm = np.maximum(W0[0] + W0[1], 1e-9)

        def mean(f):
            z = f.reshape(-1, N); o = np.zeros((NR + 3, N))
            for d, ww in ((0, 1 - fr), (1, fr)): np.add.at(o, i0.ravel() + d, z * ww.ravel()[:, None])
            o = (o / norm[:, None])[:NR]
            return np.pad(o, ((0, 0), ((NZ - N) // 2,) * 2), mode="edge")
        m2, m1 = mean(r2), mean(r1); v1, v2 = vel(p, 1), vel(q, 2); clean = lambda v, d: np.where(d > .08, v / np.maximum(d, .08), 0)
        back = (1 - fr)[:, :, None] * np.pad(m2[:, (NZ - N) // 2:(NZ + N) // 2], ((0, 3), (0, 0)))[i0] + fr[:, :, None] * np.pad(m2[:, (NZ - N) // 2:(NZ + N) // 2], ((0, 3), (0, 0)))[i0 + 1]
        uneven.append(round(float((np.abs(r2 - back) * (R < NR - 1)[:, :, None]).sum() / r2.sum()), 3))  # share of the drop that the round mean misplaces
        y0, x0 = (n // COLS) * NR, (n % COLS) * NZ; t = (slice(y0, y0 + NR), slice(x0, x0 + NZ))
        a[t] = np.stack([np.clip(np.round(m2 * 200), 0, 255).astype("u1"), enc(clean(v1[0], m1)), enc(clean(v1[1], m1))], -1)
        b[t] = np.stack([enc(clean(v2[0], m2)), enc(clean(v2[1], m2)), np.clip(np.round(m1 * 200), 0, 255).astype("u1")], -1)
        ring = []
        for pts in L[n]:
            if len(pts) < 24: continue
            x, y = (pts[:, 0] - cx + N / 2) % N - N / 2, (pts[:, 1] - cy + N / 2) % N - N / 2; z = (pts[:, 2] - s + N / 2) % N - N / 2
            th, rr = np.arctan2(y, x), np.hypot(x, y); bins = np.floor((th + np.pi) / 2 / np.pi * 48).astype(int) % 48
            if len(set(bins)) < 40: continue                                       # not a loop round the axis
            f2 = lambda v: [round(float(u), 1) for u in np.interp(np.arange(48), sorted(set(bins)), [v[bins == i].mean() for i in sorted(set(bins))])]
            ring.append([f2(rr), f2(z)])
        meta.append(dict(z=round(cz - s + 0., 2), track=round(unwrap, 1), amount=round(float(As["N2"][n])), lines=ring))
    (HERE / "data").mkdir(exist_ok=True); png(HERE / "data" / f"{k}-a.png", a); png(HERE / "data" / f"{k}-b.png", b)
    print(k, nf, "frames, unevenness", uneven[::6], [len(m["lines"]) for m in meta][::6], flush=True)
    return dict(frames=nf, every=4, box=N, rows=rows, cols=COLS, uneven=uneven, frame=meta)


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True); src = (HERE.parent / "solver.c").read_text(); T = Path(tempfile.mkdtemp()); EXE = str(T / "s")
    old = "for (long l = 0; l < 2 * N; l++) o[l] = creal(p[l]) * creal(p[l]) + cimag(p[l]) * cimag(p[l]);\n      fwrite(o, 4, 2 * N, fr);"
    assert src.count(old) == 1 and src.count("o = malloc(8 * N)") == 1                  # save the fields themselves, not only the densities
    (T / "s.c").write_text(src.replace("o = malloc(8 * N)", "o = malloc(16 * N)").replace(old, "for (long l = 0; l < 2 * N; l++) { o[2 * l] = creal(p[l]); o[2 * l + 1] = cimag(p[l]); }\n      fwrite(o, 4, 4 * N, fr);"))
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fno-finite-math-only", "-fopenmp", str(T / "s.c"), "-o", EXE, "-lm"], check=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(run, CASES))
    print("runs done", flush=True)
    with ThreadPoolExecutor(3) as ex: M = dict(zip(CASES, ex.map(export, CASES)))
    (HERE / "data/meta.json").write_text(json.dumps(M, separators=(",", ":")))
