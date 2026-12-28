"""stop.py PLAN PROCS THREADS : the white of 20261230-wide again (nothing touched after t=0). Every 5 time units, points sitting on the vortex lines are followed (to the nearest point of the line at the next look, <= 6 cells) and the waves round each point are read, across the line, in 16 directions out to 40 cells:
  out  = phase change going away from the line at 4-8 cells, mean of all directions (+ = waves sent OUT; the law makes waves run towards growing phase)
  over = its one-sided part (waves of others passing over)
  beat = how fast the phase turns at 6-10 cells
  wall = in the direction where it is nearest: the distance (cells) where the outgoing waves end (radial phase change <= 0), 40 if none
  beyond = beat 4-10 cells behind that place, in that direction
 rows: track, t, kind (1 ring, 0 goes round the box), length of its line, x, y, z, out, over, beat, wall, beyond"""
import ctypes, json, os, pickle, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
import numpy as np, scipy.fft as sf
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
H = Path(__file__).resolve().parent; W = H.parent / "20261230-wide"; sys.path[:0] = [str(H.parent / "20261222-vortex-lineage")]
import common, lineage
KEEP = Path(os.environ.get("KEEP", tempfile.gettempdir())); TH = np.arange(16) * 2 * np.pi / 16; R = np.arange(2., 53, 2)
def read(B, P, dt, h, x, t):   # x points, t tangents
    u = np.cross(t, np.where(abs(t[:, :1]) < .7, [[1., 0, 0]], [[0, 1., 0]])); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(t, u)
    X = x[:, None, None] + R[None, None, :, None] * (np.cos(TH)[None, :, None, None] * u[:, None, None] + np.sin(TH)[None, :, None, None] * v[:, None, None]); C = np.moveaxis(X, -1, 0); g = lambda A: map_coordinates(A.real, C, order=1, mode="grid-wrap") + 1j * map_coordinates(A.imag, C, order=1, mode="grid-wrap")
    z, y = g(B), g(P); d = np.angle(z[:, :, 1:] * np.conj(z[:, :, :-1])) / (2 * h); w = np.angle(z * np.conj(y)) / dt; q = d[:, :, 1:3].mean(2); out = q.mean(1); over = 2 * abs((q * np.exp(-1j * TH)).mean(1))
    s = (d[:, :, 1:-1] + d[:, :, 2:]) / 2; s = (s + np.roll(s, 1, 1) + np.roll(s, -1, 1)) / 3; hit = s[:, :, :18] <= 0   # s[j]: between R[j+1] and R[j+3], centre R[j+2] = 6 + 2 j cells
    k = np.where(hit.any(2), hit.argmax(2), 17); a = k.argmin(1); n = np.arange(len(x)); k = k[n, a]; far = np.where(hit[n, a].any(1), R[k + 2], 40); beyond = np.stack([w[n, a, k + 2 + j] for j in (2, 3, 4, 5)]); return out, over, np.median(w[:, :, 2:5], (1, 2)), far, np.median(beyond, 0)
def case(k, c, d, so, threads):
    out = H / d / f"{k}.npz"; ck = KEEP / f"stop-{Path(d).name}-{k}.pkl"
    if out.exists(): return
    os.environ["OMP_NUM_THREADS"] = str(threads); lib = ctypes.CDLL(so); lib.trace.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_double]; n, h, dt = c["n"], c["h"], c["dt"]; e = round(c["every"] / dt); f4 = np.float32
    q = 2 * np.pi * np.fft.fftfreq(n, h); k2 = q[:, None, None] ** 2 + q[None, :, None] ** 2 + q[None, None] ** 2; half = np.exp(dt / 2 * (1 - (1 + 1j * c["b"]) * k2)).astype("c8"); E = np.exp(dt * (1 - (1 + 1j * c["b"]) * k2)).astype("c8"); S = [slice(i, i + 8) for i in range(0, n, 8)]; t0 = time.time()
    if ck.exists(): i0, A, tr, nid, rows, sec = pickle.loads(ck.read_bytes()); print(k, "goes on from", i0 * dt, flush=True)
    else:
        g = np.random.default_rng(c["seed"]); A = (.01 * (g.normal(size=(n,) * 3) + 1j * g.normal(size=(n,) * 3))).astype("c8"); i0, tr, nid, rows, sec = 0, (np.zeros((0, 3)), np.zeros(0, int)), 0, [], 0
        if c.get("twin"): A = A * (1 + f4(c["twin"]) * np.random.default_rng([c["seed"], c["who"]]).normal(size=A.shape).astype("f4"))
    with ThreadPoolExecutor(threads) as ex, sf.set_workers(threads), np.errstate(all="ignore"), tempfile.TemporaryDirectory() as tmp:
        def lin(X, M): F = sf.fftn(X); list(ex.map(lambda s: np.multiply(F[s], M[s], out=F[s]), S)); return sf.ifftn(F, overwrite_x=True)
        def react(s): a2 = A[s].real ** 2 + A[s].imag ** 2; l = np.log1p(f4(2 * dt) * a2); g = np.exp(f4(-.5) * l); o = f4(-.5 * c["c"]) * l; A[s] *= g * np.cos(o) + 1j * (g * np.sin(o))
        if i0 == 0: A = lin(A, half)
        for i in range(i0 + 1, round(c["T"] / dt) + 1):
            list(ex.map(react, S)); m = i % e
            if m == e - 1 and i * dt >= c["from"] - 1: P = lin(A, half); A = lin(A, E); continue
            if m % 10: A = lin(A, E); continue
            B = lin(A, half); A = lin(B, half)   # split each full time unit, as wide.py did, so its records come again
            if m == 0 and i * dt >= c["from"] - 1e-6:
                Z = np.ascontiguousarray(B, "c16"); p = f"{tmp}/l"; assert lib.trace(Z.ctypes.data, n, p.encode(), i * dt) == 0; F = [x for x in lineage.frame(common.read_lines(p)[0][2]) if x["L"] >= lineage.LMIN]
                if F:
                    pts, tan, piece = [], [], []
                    for j, x in enumerate(F): p = x["p"]; s = sum(np.roll(p, a, 0) for a in range(-3, 4)) / 7 if x["ring"] else p; t = np.roll(s, -3, 0) - np.roll(s, 3, 0); t = t - n * np.round(t / n); pts.append(s % n); tan.append(t / np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]); piece.append(np.full(len(p), j))
                    pts, tan, piece = map(np.concatenate, (pts, tan, piece)); pts = pts % n; pts[pts >= n] = 0; K = cKDTree(pts, boxsize=n); x, ids = tr; dist, near = K.query(x) if len(x) else (np.zeros(0), np.zeros(0, int)); ok = dist <= 6; near, ids = near[ok], ids[ok]; keep, used = [], []
                    for a in np.argsort(ids): 
                        if not used or np.linalg.norm((pts[near[a]] - pts[used] + n / 2) % n - n / 2, axis=1).min() >= 4: keep.append(a); used.append(near[a])
                    near, ids = list(near[keep]), list(ids[keep]); free = np.ones(len(pts), bool)
                    for a in near: free[K.query_ball_point(pts[a], 8)] = False
                    while free.any(): a = int(np.argmax(free)); near.append(a); ids.append(nid); nid += 1; free[K.query_ball_point(pts[a], 8)] = False
                    near, ids = np.array(near), np.array(ids); tr = pts[near], ids; g = read(B, P, dt, h, *(v[near] for v in (pts, tan))); L = np.array([y["L"] for y in F]); r = np.array([y["ring"] for y in F]); rows.append(np.column_stack([ids, np.full(len(ids), i * dt), r[piece[near]], L[piece[near]], tr[0], *g]).astype("f4"))
                else: tr = np.zeros((0, 3)), np.zeros(0, int)
            if i % round(100 / dt) == 0 and i < round(c["T"] / dt): y = ck.with_suffix(".new"); y.write_bytes(pickle.dumps((i, A, tr, nid, rows, sec + time.time() - t0))); y.replace(ck)
    V = np.concatenate(rows); np.savez_compressed(out, rows=V, params=json.dumps(c), seconds=round(sec + time.time() - t0)); ck.unlink(missing_ok=True); print(k, round(sec + time.time() - t0), "s", len(V), "rows", flush=True)
def go(a): case(*a)
if __name__ == "__main__":
    P = json.loads((H / sys.argv[1]).read_text()); (H / P["dir"]).mkdir(exist_ok=True); KEEP.mkdir(exist_ok=True); so = str(Path(tempfile.mkdtemp()) / "tracer.so"); subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp", "-shared", "-fPIC", str(W / "tracer.c"), "-o", so, "-lm"], check=True)
    with ProcessPoolExecutor(int(sys.argv[2])) as ex: list(ex.map(go, [(k, c, P["dir"], so, int(sys.argv[3])) for k, c in P["cases"].items()]))
