"""rings.py (ring.py of 20261228-taiji-ring, with one more reading: thread) run PLAN GROUP JOBS : 3D white of a medium that beats at every place, untouched after t=0. Do the cores of the taiji close into rings, does every cut of such a ring show a taiji, and do the rings last?
 law  A_t = A + (1 + i b) lap A - (1 + i c)|A|^2 A   (even; b and c are fixed before t=0; start: tiny noise)
 Put in: the law, noise. Not put in: any line, ring, spiral, handedness.
 A ring = a closed vortex line that does not go round the box, length >= LMIN (lineage.py). Followed by nearness from frame to frame.
 A CUT = at a point of the ring, the plane across it. TAIJI in a cut = the conditions of 20261227-taiji/ruler.py on 7 circles round the line (R = 6 or 8 cells): |a0| <= .25, |a1| >= .5, border turning one way by 45-180 degrees. Up to 24 cuts per ring.
 Chance = the same ring put at a random other place of the same field."""
import ctypes, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.fft import fftn, ifftn
from scipy.ndimage import map_coordinates
H = Path(__file__).resolve().parent; T = H.parent / "20261228-taiji-ring"; sys.path[:0] = [str(H.parent / "20261222-vortex-lineage"), str(T)]
import common, lineage
RR, K, M, CUTS = (6, 8), 7, 64, 24
def grow(c):
    n, h, dt = c["n"], c["h"], c["dt"]; g = np.random.default_rng(c["seed"]); q = 2 * np.pi * np.fft.fftfreq(n, h); k2 = q[:, None, None] ** 2 + q[None, :, None] ** 2 + q[None, None] ** 2
    A = .01 * (g.normal(size=(n,) * 3) + 1j * g.normal(size=(n,) * 3)); E = np.exp(dt * (1 - (1 + 1j * c["b"]) * k2)); e = round(c["every"] / dt); half = np.exp(dt / 2 * (1 - (1 + 1j * c["b"]) * k2)); A = ifftn(half * fftn(A))
    for i in range(1, round(c["T"] / dt) + 1):
        a2 = abs(A) ** 2; A = A * np.exp(-.5j * c["c"] * np.log1p(2 * dt * a2)) / np.sqrt(1 + 2 * dt * a2)
        if i % e == 0: B = ifftn(half * fftn(A)); yield i * dt, B; A = ifftn(half * fftn(B))
        else: A = ifftn(E * fftn(A))
def cuts(f, p, off=0.):
    """per cut: taiji or not, turn of the border seen along the line, direction of the outer circle"""
    m = len(p); w = 5; s = sum(np.roll(p, j, 0) for j in range(-w, w + 1)) / (2 * w + 1); t = np.roll(s, -3, 0) - np.roll(s, 3, 0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
    i = np.linspace(0, m, min(CUTS, m), endpoint=False).astype(int); s, t = s[i], t[i]; u = s - p.mean(0); u -= (u * t).sum(1)[:, None] * t; u /= np.maximum(np.linalg.norm(u, axis=1), 1e-9)[:, None]; v = np.cross(t, u); th = np.arange(M) * 2 * np.pi / M
    ok = np.zeros(len(i), bool); turn = np.zeros(len(i)); out = np.zeros(len(i))
    for R in RR:
        r = np.linspace(.25 * R, R, K); X = (s + off)[:, None, None] + r[None, :, None, None] * (np.cos(th)[None, None, :, None] * u[:, None, None] + np.sin(th)[None, None, :, None] * v[:, None, None]); S = np.where(map_coordinates(f, np.moveaxis(X, -1, 0), order=1, mode="grid-wrap") > 0, 1., -1.)
        a0 = S.mean(-1); a1 = (S * np.exp(-1j * th)).mean(-1); d = np.degrees(np.angle(a1[:, 1:] * np.conj(a1[:, :-1]))); T = d.sum(1); g = (abs(a0) <= .25).all(1) & (abs(a1) >= .5).all(1) & (d * np.sign(T)[:, None] >= -6).all(1) & (abs(T) >= 45) & (abs(T) <= 180); ok |= g; turn[g] = -T[g]; out[g] = np.degrees(np.angle(np.conj(a1[g, -1])))
    return ok, turn, out
def round_(p):
    """1 = a flat circle, near 0 = a crumpled or folded line: area enclosed (largest shadow) over that of a circle of the same length"""
    q = np.concatenate([p, p[:5]]); q = np.stack([np.convolve(q[:, a], np.ones(5) / 5, "valid") for a in range(3)], 1)[:len(p)]; e = np.roll(q, -1, 0) - q; q = q - q.mean(0); return float(np.linalg.norm(np.cross(q, e).sum(0)) / 2 * 4 * np.pi / np.linalg.norm(e, axis=1).sum() ** 2)
def thread(A, p, d):
    """how often the phase winds along the ring, read d cells inside it (towards its middle): the net number of other lines through its hole. None if the reading is not clear (small amplitude or a phase step over 2 radians)"""
    s = sum(np.roll(p, j, 0) for j in range(-5, 6)) / 11; t = np.roll(s, -3, 0) - np.roll(s, 3, 0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; u = p.mean(0) - s; u -= (u * t).sum(1)[:, None] * t; u /= np.maximum(np.linalg.norm(u, axis=1), 1e-9)[:, None]; X = (s + d * u).T
    z = map_coordinates(A.real, X, order=1, mode="grid-wrap") + 1j * map_coordinates(A.imag, X, order=1, mode="grid-wrap"); q = np.angle(np.roll(z, -1) * np.conj(z)); return None if abs(z).min() < .15 or abs(q).max() > 2 else int(round(q.sum() / 2 / np.pi))
def one(a):
    k, c, d, so = a; t0 = time.time(); lib = ctypes.CDLL(so); lib.trace.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_double]; n = c["n"]; g = np.random.default_rng([c["seed"], 7]); live, done, prev, tot = [], [], None, []
    with tempfile.TemporaryDirectory() as w, np.errstate(all="ignore"):
        for t, A in grow(c):
            if not np.isfinite(A).all(): tot.append((t, None)); break
            if t < c["from"] - 1e-6: continue
            q = f"{w}/{t:.2f}".encode(); A = np.ascontiguousarray(A); lib.trace(A.ctypes.data, n, q, t); F = [x for x in lineage.frame(common.read_lines(q.decode())[0][2]) if x["L"] >= lineage.LMIN]; os.remove(q)
            tot.append((round(t, 2), round(sum(x["L"] for x in F)), sum(x["ring"] for x in F), sum(x["kind"] == "through" for x in F)))
            par, chi = {}, {}
            if prev is not None:
                for i, j in lineage.link(prev, F, (n,) * 3): par.setdefault(j, []).append(i); chi.setdefault(i, []).append(j)
            new = []
            for L in live:
                ch = chi.get(L["i"], []); same = len(ch) == 1 and len(par[ch[0]]) == 1 and F[ch[0]]["ring"]
                if same: L["i"] = ch[0]; new.append(L)
                else: L["end"] = "shrank away" if not ch else "met another" if any(len(par[j]) > 1 for j in ch) else "came apart" if len(ch) > 1 else "became a line"; done.append(L)
            had = {L["i"] for L in new}
            for j, x in enumerate(F):
                if x["ring"] and j not in had: new.append(dict(i=j, t0=t, how="first look" if prev is None else "from nothing" if j not in par else "from " + ("rings" if all(prev[i]["ring"] for i in par[j]) else "lines"), L=[], ok=[], ch=[], hand=[], round=[], at=[]))
            f = A.real
            for L in new:
                p = F[L["i"]]["p"]; ok, T, D = cuts(f, p); co = cuts(f, p, g.uniform(0, n, 3))[0]; L["L"].append(round(F[L["i"]]["L"], 1)); L["ok"].append(round(float(ok.mean()), 2)); L["ch"].append(round(float(co.mean()), 2)); L["hand"].append(int(np.sign(T[ok]).sum())); L["round"].append(round(round_(p), 2)); L["at"].append([round(float(v) % n, 1) for v in p.mean(0)]); L.setdefault("thread", []).append(thread(A, p, 2.5) if L["round"][-1] >= .7 else None); L.setdefault("ext", []).append(round(float(np.ptp(p, 0).max()) / n, 2))
            live, prev = new, F
    for L in live: L["end"] = "still there"
    R = done + live; [L.pop("i") for L in R]; o = dict(case=k, params=c, total=tot, rings=R, seconds=round(time.time() - t0)); (H / d / f"{k}.json").write_text(json.dumps(o, default=lambda v: v.item())); return o
def say(o):
    from collections import Counter
    R = o["rings"]; T = o["total"]; ev = o["params"]["every"]; print(o["case"], o["seconds"], "s | length, rings, lines:", [x[1:] for x in T[::max(1, len(T) // 7)]], "\n   rings", len(R), dict(Counter(L["end"] for L in R)), "| longest lives (time, length first-most-last, taiji share, roundness):", [(round(len(L["L"]) * ev), L["L"][0], max(L["L"]), L["L"][-1], round(float(np.mean(L["ok"])), 2), "round %.2f" % np.mean(L["round"]), L["end"]) for L in sorted(R, key=lambda L: -len(L["L"]))[:4]], flush=True)
if __name__ == "__main__":
    P = json.loads((H / sys.argv[2]).read_text()); (H / P["dir"]).mkdir(exist_ok=True); so = str(Path(tempfile.mkdtemp()) / "tracer.so"); subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", str(T / "tracer.c"), "-o", so, "-lm"], check=True)
    with ProcessPoolExecutor(int(sys.argv[4])) as ex:
        for o in ex.map(one, [(k, c, P["dir"], so) for k, c in P[sys.argv[3]].items() if not (H / P["dir"] / f"{k}.json").exists()]): say(o)
