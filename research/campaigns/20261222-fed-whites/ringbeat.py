"""ringbeat.py CORE every t0 t1 : beat of the longest ring's size, measured two ways (cells, and mean distance of its cells from its middle)."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "20261222-many-whites"))
import tori


def period(dt, y):
    x = np.arange(len(y)); y = y - np.polyval(np.polyfit(x, y, 2), x); P = np.abs(np.fft.rfft(y * np.hanning(len(y)), 16 * len(y))) ** 2; k = P[32:].argmax() + 32; return round(float(16 * len(y) * dt / k), 2), round(float(y.std()), 4)


core, ev, a, b = sys.argv[1], *map(float, sys.argv[2:5]); F = np.fromfile(core, "u1").reshape(-1, 64, 64, 64); prev = None; C = []; R = []
for i in range(round(a / ev), round(b / ev)):
    P = [r for r in tori.shape.report(F[i] > 100, 30)]
    if not P: break
    r = max(P, key=lambda r: r["cells"] if prev is None else (r["mask"] & prev).sum()); prev = r["mask"]; x = np.argwhere(r["mask"]).astype(float)
    m = np.angle(np.exp(2j * np.pi * x / 64).mean(0)) * 64 / 2 / np.pi; d = (x - m + 32) % 64 - 32; d -= d.mean(0); C.append(r["cells"]); R.append(np.sqrt((d ** 2).sum(1)).mean())
print(Path(core).stem, "frames", len(C), "cells beat (period, spread)", period(ev, np.log(C)), "radius beat", period(ev, np.log(R)), "radius", [round(float(v), 1) for v in R[::max(1, len(R) // 10)]])
