"""T1: the same damped GPE quench in a torus-shaped space (periodic) and in a box with hard walls.

    psi_t = -(i + gamma) [ -1/2 lap(psi) + g(|psi|^2 - mu) psi ]     (genesis/models/gpe_local.py, RK4)

The law, coefficients, time step and t=0 noise are those of genesis.models.gpe_local (P11), unchanged.
The only difference between the two spaces is what lies beyond the last cell:
  torus: the opposite side (np.roll, genesis.models.gpe_local.laplacian, byte for byte);
  box:   psi = 0 (an infinitely high wall, a closed container).
The same seed gives the same initial array in both spaces (paired).

Recorded every `every` time units (all measured, nothing fed back into the field):
  nbar   mean density in the bulk (box: cells at least MARGIN from a wall; torus: all cells)
  vort   fraction of bulk plaquettes with nonzero phase winding (all orientations)
  flow   mean of (1/2)|psi|^2|v|^2 in the bulk, v = Im(psi* grad psi)/|psi|^2 (central differences)
  wind   torus only: per axis, the most common total winding along closed lines, and the fraction of
         lines that share it
Saved also: mid-plane density and a projection of vortex plaquettes every `snap_every` time units,
and the final field (complex64).

    python run.py --space torus --dim 3 --n 48 --seed 151201 --T 3000 --out DIR
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from genesis.models import gpe_local  # noqa: E402

MARGIN = 3


def lap_box(psi):
    out = -2.0 * psi.ndim * psi
    for ax in range(psi.ndim):
        up = np.zeros_like(psi)
        dn = np.zeros_like(psi)
        sl_a = [slice(None)] * psi.ndim
        sl_b = [slice(None)] * psi.ndim
        sl_a[ax], sl_b[ax] = slice(1, None), slice(None, -1)
        up[tuple(sl_b)] = psi[tuple(sl_a)]   # neighbour at i+1, zero beyond the wall
        dn[tuple(sl_a)] = psi[tuple(sl_b)]   # neighbour at i-1, zero beyond the wall
        out = out + up + dn
    return out


def make_stepper(space, p):
    lap = gpe_local.laplacian if space == "torus" else lap_box
    g, mu, gam, dt = p["g"], p["mu"], p["gamma"], p["dt"]

    def rhs(psi):
        return -(1j + gam) * (-0.5 * lap(psi) + g * (np.abs(psi) ** 2 - mu) * psi)

    def step(psi):
        k1 = rhs(psi)
        k2 = rhs(psi + 0.5 * dt * k1)
        k3 = rhs(psi + 0.5 * dt * k2)
        k4 = rhs(psi + dt * k3)
        return psi + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)

    return step


def wrap(d):
    return (d + np.pi) % (2 * np.pi) - np.pi


def bulk_slices(shape, space):
    if space == "torus":
        return tuple(slice(None) for _ in shape)
    return tuple(slice(MARGIN, s - MARGIN) for s in shape)


def plaquettes(theta, space):
    """Integer windings of every elementary square, one array per orientation (a, b).
    torus: all squares (wrapping); box: only squares inside the grid. Shape = theta's (torus) or one less
    along a and b (box); index = lower corner."""
    out = {}
    nd = theta.ndim
    for a in range(nd):
        for b in range(a + 1, nd):
            if space == "torus":
                t00 = theta
                t10 = np.roll(theta, -1, a)
                t11 = np.roll(t10, -1, b)
                t01 = np.roll(theta, -1, b)
            else:
                def sub(da, db):
                    sl = [slice(None)] * nd
                    sl[a] = slice(da, theta.shape[a] - 1 + da)
                    sl[b] = slice(db, theta.shape[b] - 1 + db)
                    return theta[tuple(sl)]
                t00, t10, t11, t01 = sub(0, 0), sub(1, 0), sub(1, 1), sub(0, 1)
            w = wrap(t10 - t00) + wrap(t11 - t10) + wrap(t01 - t11) + wrap(t00 - t01)
            out[(a, b)] = np.rint(w / (2 * np.pi)).astype(np.int8)
    return out


def vortex_measure(psi, space):
    theta = np.angle(psi)
    pl = plaquettes(theta, space)
    n_def, n_all = 0, 0
    proj = np.zeros(psi.shape[:2], dtype=np.int32)
    for (a, b), w in pl.items():
        if space == "torus":
            sel = w
        else:
            sel = w[tuple(slice(MARGIN, s - MARGIN) for s in w.shape)]
        nz = sel != 0
        n_def += int(nz.sum())
        n_all += sel.size
        if psi.ndim == 3:
            full = np.zeros(psi.shape, dtype=bool)
            full[tuple(slice(0, s) for s in w.shape)] = w != 0
            proj += full.sum(axis=2)
        else:
            full = np.zeros(psi.shape, dtype=bool)
            full[tuple(slice(0, s) for s in w.shape)] = w != 0
            proj += full
    return n_def / n_all, n_def, proj


def flow_energy(psi, space):
    lap_free = space == "torus"
    tot = 0.0
    nd = psi.ndim
    for ax in range(nd):
        if lap_free:
            dpsi = (np.roll(psi, -1, ax) - np.roll(psi, 1, ax)) / 2.0
            j = np.imag(np.conj(psi) * dpsi)
        else:
            j = np.zeros(psi.shape)
            a = [slice(None)] * nd
            b = [slice(None)] * nd
            c = [slice(None)] * nd
            a[ax], b[ax], c[ax] = slice(2, None), slice(None, -2), slice(1, -1)
            j[tuple(c)] = np.imag(np.conj(psi[tuple(c)]) * (psi[tuple(a)] - psi[tuple(b)]) / 2.0)
        tot = tot + j ** 2
    n = np.maximum(np.abs(psi) ** 2, 1e-12)
    e = 0.5 * tot / n                       # (1/2) n v^2 = (1/2) j^2 / n
    return float(e[bulk_slices(psi.shape, space)].mean())


def windings(psi):
    """Torus only: total phase winding along every closed line, per axis -> (mode, fraction sharing it)."""
    theta = np.angle(psi)
    res = []
    for ax in range(psi.ndim):
        w = np.rint(wrap(np.roll(theta, -1, ax) - theta).sum(axis=ax) / (2 * np.pi)).astype(int).ravel()
        vals, cnt = np.unique(w, return_counts=True)
        k = int(np.argmax(cnt))
        res.append((int(vals[k]), float(cnt[k] / w.size)))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--space", choices=["torus", "box"], required=True)
    ap.add_argument("--dim", type=int, choices=[2, 3], required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--T", type=float, default=3000.0)
    ap.add_argument("--every", type=float, default=10.0)
    ap.add_argument("--snap_every", type=float, default=100.0)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()

    p = dict(gpe_local.DEFAULTS)
    rng = np.random.default_rng(a.seed)
    shape = (a.n,) * a.dim
    psi = gpe_local.make_initial(shape, rng, p)
    init_hash = hashlib.sha256(psi.tobytes()).hexdigest()
    step = make_stepper(a.space, p)
    dt = p["dt"]
    n_steps = int(round(a.T / dt))
    rec_every = int(round(a.every / dt))
    snap_every = int(round(a.snap_every / dt))
    mid = a.n // 2

    ts, nbar, vort, ndef, flow, wind = [], [], [], [], [], []
    snaps_t, snaps_rho, snaps_v = [], [], []
    for i in range(n_steps + 1):
        if i % rec_every == 0:
            if not np.all(np.isfinite(psi)):
                raise SystemExit("non-finite field")
            rho = np.abs(psi) ** 2
            ts.append(i * dt)
            nbar.append(float(rho[bulk_slices(shape, a.space)].mean()))
            v, nd_, proj = vortex_measure(psi, a.space)
            vort.append(v)
            ndef.append(nd_)
            flow.append(flow_energy(psi, a.space))
            wind.append(windings(psi) if a.space == "torus" else [])
            if i % snap_every == 0:
                snaps_t.append(i * dt)
                snaps_rho.append((rho[:, :, mid] if a.dim == 3 else rho).astype(np.float16))
                snaps_v.append(proj.astype(np.uint16))
        if i < n_steps:
            psi = step(psi)

    a.out.mkdir(parents=True, exist_ok=True)
    name = f"{a.space}-{a.dim}d-n{a.n}-s{a.seed}"
    wind_arr = np.array([[w[0] for w in ww] for ww in wind]) if a.space == "torus" else np.zeros((len(ts), 0))
    wfrac_arr = np.array([[w[1] for w in ww] for ww in wind]) if a.space == "torus" else np.zeros((len(ts), 0))
    np.savez_compressed(
        a.out / f"{name}.npz", t=np.array(ts), nbar=np.array(nbar), vort=np.array(vort), ndef=np.array(ndef),
        flow=np.array(flow), wind=wind_arr, wfrac=wfrac_arr, snap_t=np.array(snaps_t),
        snap_rho=np.array(snaps_rho), snap_v=np.array(snaps_v), final=psi.astype(np.complex64))
    meta = {"space": a.space, "dim": a.dim, "n": a.n, "seed": a.seed, "T": a.T, "params": p,
            "init_sha256": init_hash, "final_sha256": hashlib.sha256(psi.tobytes()).hexdigest()}
    (a.out / f"{name}.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
