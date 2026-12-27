"""wide.py PLAN PROCS THREADS : the white of 20261229-balance (complex Ginzburg-Landau, nothing touched after t=0) in wide boxes, in single precision, able to go on after a stop (state kept in $KEEP every 100 time units).
 Rings are read and followed by the same rules as rings.py (lineage.link, one-to-one). New readings of the waves round a ring, in the cuts across it (median over the cuts), circles of 4, 6, 8 cells round the line:
  out  = how fast the phase changes going AWAY from the line, the same in all directions (radians per unit): waves the ring itself sends out
  over = the part that changes sign from one side to the other: waves of others that pass OVER the ring
  half = share of cuts cut in two halves but not wrapped (|a0| <= .25, |a1| >= .5, border turns < 45 degrees)"""
import ctypes, json, os, pickle, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
import numpy as np, scipy.fft as sf
from scipy.ndimage import map_coordinates
H = Path(__file__).resolve().parent; T = H.parent / "20261228-taiji-ring"; sys.path[:0] = [str(H.parent / "20261222-vortex-lineage"), str(T)]
import common, lineage
from ring import cuts, round_
KEEP = Path(os.environ.get("KEEP", tempfile.gettempdir())); th = np.arange(32) * 2 * np.pi / 32
def waves(A, p, h):
    m = len(p); s = sum(np.roll(p, j, 0) for j in range(-5, 6)) / 11; t = np.roll(s, -3, 0) - np.roll(s, 3, 0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; i = np.linspace(0, m, min(24, m), endpoint=False).astype(int); s, t = s[i], t[i]; u = s - p.mean(0); u -= (u * t).sum(1)[:, None] * t; u /= np.maximum(np.linalg.norm(u, axis=1), 1e-9)[:, None]; v = np.cross(t, u)
    r = np.array([2., 4, 6, 8]); X = s[:, None, None] + r[None, :, None, None] * (np.cos(th)[None, None, :, None] * u[:, None, None] + np.sin(th)[None, None, :, None] * v[:, None, None]); C = np.moveaxis(X, -1, 0); z = map_coordinates(A.real, C, order=1, mode="grid-wrap") + 1j * map_coordinates(A.imag, C, order=1, mode="grid-wrap")
    d = np.angle(z[:, 1:] * np.conj(z[:, :-1])) / (2 * h); o = d[:, 1:].mean((1, 2)); w = 2 * abs((d[:, 1:] * np.exp(-1j * th)).mean((1, 2))); S = np.where(z.real > 0, 1., -1.); a0 = S.mean(-1); a1 = (S * np.exp(-1j * th)).mean(-1); tr = np.degrees(np.angle(a1[:, 1:] * np.conj(a1[:, :-1]))).sum(1); hf = (abs(a0) <= .25).all(1) & (abs(a1) >= .5).all(1) & (abs(tr) < 45)
    return round(float(np.median(o)), 3), round(float(np.median(w)), 3), round(float(hf.mean()), 2)
def case(k, c, d, so, threads=4):
    out = H / d / f"{k}.json"; ck = KEEP / f"{d}-{k}.pkl"
    if out.exists(): return
    os.environ["OMP_NUM_THREADS"] = str(threads); lib = ctypes.CDLL(so); lib.trace.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_double]; n, h, dt = c["n"], c["h"], c["dt"]; e = round(c["every"] / dt); f4 = np.float32
    q = 2 * np.pi * np.fft.fftfreq(n, h); k2 = q[:, None, None] ** 2 + q[None, :, None] ** 2 + q[None, None] ** 2; half = np.exp(dt / 2 * (1 - (1 + 1j * c["b"]) * k2)).astype("c8"); E = np.exp(dt * (1 - (1 + 1j * c["b"]) * k2)).astype("c8"); del k2; S = [slice(i, i + 8) for i in range(0, n, 8)]; t0 = time.time()
    if ck.exists(): i0, A, live, done, prev, tot, sec = pickle.loads(ck.read_bytes()); print(k, "goes on from", i0 * dt, flush=True)
    else: g = np.random.default_rng(c["seed"]); A = (.01 * (g.normal(size=(n,) * 3) + 1j * g.normal(size=(n,) * 3))).astype("c8"); A = A * (1 + np.float32(c["twin"]) * np.random.default_rng([c["seed"], c["who"]]).normal(size=A.shape).astype("f4")) if c.get("twin") else A; i0, live, done, prev, tot, sec = 0, [], [], None, [], 0
    with ThreadPoolExecutor(threads) as ex, sf.set_workers(threads), np.errstate(all="ignore"), tempfile.TemporaryDirectory() as w:
        def lin(X, M): F = sf.fftn(X); list(ex.map(lambda s: np.multiply(F[s], M[s], out=F[s]), S)); return sf.ifftn(F, overwrite_x=True)
        def react(s): a2 = A[s].real ** 2 + A[s].imag ** 2; l = np.log1p(f4(2 * dt) * a2); g = np.exp(f4(-.5) * l); o = f4(-.5 * c["c"]) * l; A[s] *= g * np.cos(o) + 1j * (g * np.sin(o))
        if i0 == 0: A = lin(A, half)
        for i in range(i0 + 1, round(c["T"] / dt) + 1):
            list(ex.map(react, S))
            if i % e: A = lin(A, E); continue
            B = lin(A, half); t = i * dt; A = lin(B, half)
            if t >= c["from"] - 1e-6:
                Z = np.ascontiguousarray(B, "c16"); p_ = f"{w}/l".encode(); r_ = lib.trace(Z.ctypes.data, n, p_, t); assert r_ == 0, r_; F = [x for x in lineage.frame(common.read_lines(p_.decode())[0][2]) if x["L"] >= lineage.LMIN]
                tot.append((round(t, 2), round(sum(x["L"] for x in F)) if np.isfinite(B).all() else None, sum(x["ring"] for x in F), sum(x["kind"] == "through" for x in F))); par, chi = {}, {}
                if prev is not None:
                    for a, b in lineage.link(prev, F, (n,) * 3): par.setdefault(b, []).append(a); chi.setdefault(a, []).append(b)
                new = []
                for L in live:
                    ch = chi.get(L["i"], [])
                    if len(ch) == 1 and len(par[ch[0]]) == 1 and F[ch[0]]["ring"]: L["i"] = ch[0]; new.append(L)
                    else: L["end"] = "shrank away" if not ch else "met another" if any(len(par[j]) > 1 for j in ch) else "came apart" if len(ch) > 1 else "became a line"; done.append(L)
                had = {L["i"] for L in new}
                for j, x in enumerate(F):
                    if x["ring"] and j not in had: new.append(dict(i=j, t0=t, how="first look" if prev is None else "from nothing" if j not in par else "from " + ("rings" if all(prev[a]["ring"] for a in par[j]) else "lines"), L=[], ok=[], round=[], at=[], ext=[], out=[], over=[], half=[]))
                for L in new:
                    p = F[L["i"]]["p"]; L["L"].append(round(F[L["i"]]["L"], 1)); L["round"].append(round(round_(p), 2)); L["at"].append([round(float(v) % n, 1) for v in p.mean(0)]); L["ext"].append(round(float(np.ptp(p, 0).max())))
                    if len(L["L"]) % 5 == 1: L["ok"].append(round(float(cuts(B.real, p)[0].mean()), 2)); [L[a].append(b) for a, b in zip(("out", "over", "half"), waves(B, p, h))]   # every 5th frame of a ring
                live, prev = new, F
            if i % round(100 / dt) == 0 and i < round(c["T"] / dt): x = ck.with_suffix(".new"); x.write_bytes(pickle.dumps((i, A, live, done, prev, tot, sec + time.time() - t0))); x.replace(ck)
    for L in live: L["end"] = "still there"
    R = done + live; [L.pop("i") for L in R]; small = sum(len(r["L"]) < 20 for r in R); o = dict(case=k, params=c, total=tot, rings=[r for r in R if len(r["L"]) >= 20], short_rings_left_out=small, seconds=round(sec + time.time() - t0)); out.write_text(json.dumps(o, default=lambda v: v.item())); ck.unlink(missing_ok=True)
    top = sorted(o["rings"], key=lambda r: -len(r["L"]))[:3]; print(k, o["seconds"], "s", [(r["t0"], len(r["L"]), r["L"][0], r["L"][-1], r["end"]) for r in top], flush=True)
def go(a): case(*a)
if __name__ == "__main__":
    P = json.loads((H / sys.argv[1]).read_text()); (H / P["dir"]).mkdir(exist_ok=True); KEEP.mkdir(exist_ok=True); so = str(Path(tempfile.mkdtemp()) / "tracer.so"); subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp", "-shared", "-fPIC", str(H / "tracer.c"), "-o", so, "-lm"], check=True)
    with ProcessPoolExecutor(int(sys.argv[2])) as ex: list(ex.map(go, [(k, c, P["dir"], so, int(sys.argv[3])) for k, c in P["cases"].items()]))
