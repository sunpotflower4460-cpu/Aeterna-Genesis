"""Instrument checks on synthetic fields only (no study run). python verify.py"""
from __future__ import annotations

import numpy as np

import run

ok = []

# 1. wall Laplacian = zero-padded Laplacian
rng = np.random.default_rng(1)
for shape in [(7, 9), (5, 6, 7)]:
    psi = rng.standard_normal(shape) + 1j * rng.standard_normal(shape)
    pad = np.pad(psi, 1)
    ref = -2 * len(shape) * psi
    for ax in range(len(shape)):
        for s in (1, -1):
            ref = ref + np.roll(pad, s, ax)[tuple(slice(1, -1) for _ in shape)]
    ok.append(("wall laplacian", np.allclose(run.lap_box(psi), ref)))

# 2. one vortex in 2D, centred between cells: exactly one +1 plaquette (torus and box)
n = 32
x, y = np.meshgrid(np.arange(n) - 15.5, np.arange(n) - 15.5, indexing="ij")
psi = np.tanh(np.hypot(x, y)) * np.exp(1j * np.arctan2(y, x))
for space in ("box",):
    pl = run.plaquettes(np.angle(psi), space)[(0, 1)]
    ok.append((f"one vortex {space}", int((pl != 0).sum()) == 1 and int(pl.sum()) == 1))
# on a torus a single vortex is impossible; a +/- pair gives two plaquettes summing to 0
psi2 = np.exp(1j * (np.arctan2(y, x + 8) - np.arctan2(y, x - 8)))
pl = run.plaquettes(np.angle(psi2), "torus")[(0, 1)]
ok.append(("pair on torus", int((pl != 0).sum()) >= 2 and int(pl.sum()) == 0))

# 3. uniform winding state on a 3D torus: no plaquette defect, winding (1,0,0) shared by all lines,
#    flow energy = (1/2) sin(2pi/N)^2
n = 16
xx = np.arange(n)[:, None, None] * np.ones((1, n, n))
psi = np.exp(1j * 2 * np.pi * xx / n)
v, nd_, _ = run.vortex_measure(psi, "torus")
w = run.windings(psi)
fe = run.flow_energy(psi, "torus")
ok.append(("winding state: no defects", nd_ == 0))
ok.append(("winding state: (1,0,0)", [x[0] for x in w] == [1, 0, 0] and all(x[1] == 1.0 for x in w)))
ok.append(("winding state: flow energy", abs(fe - 0.5 * np.sin(2 * np.pi / n) ** 2) < 1e-12))

# 4. a straight vortex line along z in a 3D box: one defect plaquette per z-layer in the bulk
n = 20
x, y = np.meshgrid(np.arange(n) - 9.5, np.arange(n) - 9.5, indexing="ij")
line = (np.tanh(np.hypot(x, y)) * np.exp(1j * np.arctan2(y, x)))[:, :, None] * np.ones((1, 1, n))
v, nd_, proj = run.vortex_measure(line, "box")
ok.append(("line in box: one per bulk layer", nd_ == n - 2 * run.MARGIN - 1 or nd_ == n - 2 * run.MARGIN))
ok.append(("still box: zero flow", run.flow_energy(np.ones((8, 8, 8), complex), "box") == 0.0))

for name, good in ok:
    print(("PASS " if good else "FAIL ") + name)
assert all(g for _, g in ok)
