"""INSTRUMENT CHECK, NOT A RESULT: can a law hold a torus at all? A twisted ring is PLACED (radius R, m turns of the second
phase along the ring) and left alone.   hold.py EXE DIR < list of "name law h dt T R m p..."; prints life and size."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import tori


def ring(n, h, R, m, law, p):
    x = (np.stack(np.meshgrid(*[np.arange(n)] * 3, indexing="ij")) - n / 2 + .37) * h
    r, z, th = np.hypot(x[0], x[1]), x[2], np.arctan2(x[1], x[0]); d = np.hypot(r - R, z)
    if law == "arrow":                                    # exact charge-m Hopf map of size R (m turns)
        r2 = (x ** 2).sum(0) / R ** 2; D_ = r2 + 1; a, b = (2 * r / R / D_ * np.exp(1j * th)) ** m, (2 * z / R + 1j * (r2 - 1)) / D_
        w = np.sqrt(abs(a) ** 2 + abs(b) ** 2); a, b = a / w, b / w; c = 2 * a.conj() * b; return np.stack([c.real, c.imag, abs(b) ** 2 - abs(a) ** 2])
    fat = float(os.environ.get("FAT", 0))
    ph = np.arctan2(z, r - R) - np.arctan2(z, r + R); f = np.sqrt(.5 + .5 * np.tanh(d - fat)) if fat else d / np.sqrt(d * d + 2 + (4 if law != "gp" or p[3] >= 0 else 0))
    a = f * np.exp(1j * ph); o = [a.real, a.imag]
    if law == "two" or p[3] >= 0:
        b = (1 if fat else .8) * np.sqrt(1 - f ** 2) * np.exp(1j * m * th); o += [b.real, b.imag]
    return np.stack(o)


def one(l):
    name, law, h, dt, T, R, m, *p = l.split(); p = list(map(float, p)); n = int(os.environ.get("N", 48)); o = f"{D}/{name}"; s = ring(n, float(h), float(R), int(m), law, p); v = 0 * s
    if law == "two": v[2], v[3] = -p[5] * s[3], p[5] * s[2]
    np.concatenate([s, v] if law in ("arrow", "two") else [s]).tofile(o + ".i"); ev = float(T) / 40
    e = subprocess.run([EXE, law, o, str(n), h, dt, T, str(ev), "1", "0", *map(str, p)], env={**os.environ, "INIT": o + ".i"}, capture_output=True, text=True).stderr
    F = np.fromfile(o + ".core", "u1").reshape(-1, n, n, n); q = tori.follow(F, ev, least=8); t = q["tracks"][0] if q["tracks"] else None
    return f"{l}\n   {e} longest torus: {t and (t['t0'], t['t1'], t['cells'][::5])}  cells above 0.5: {[int((f > 100).sum()) for f in F[::5]]}"


if __name__ == "__main__":
    EXE, D = sys.argv[1:3]; os.makedirs(D, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(one, [l for l in sys.stdin.read().splitlines() if l.strip()]): print(r, flush=True)
