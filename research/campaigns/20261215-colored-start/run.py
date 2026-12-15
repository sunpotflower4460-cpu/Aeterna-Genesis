"""T6: must the universe start from white? The same GPE quench on the torus (T1's law and space), started
from (a) white noise (all colours, as in every Genesis run) or (b) the same noise with every colour that the
law would grow removed ("coloured" start). A control (c) repeats (b) with g = 0 (no nonlinear term).

Colours: the eigenmodes of the lattice Laplacian on the torus (plane waves). Under the linear part, a mode
with E_k = (1/2) sum_a (2 - 2 cos k_a) grows at rate gamma (mu - E_k) when E_k < mu ("growing band") and
decays otherwise. (b) zeroes the growing band of the initial array and rescales so that sum |psi|^2 equals
that of the white array from the same seed. The FFT is used only to build the start and to measure; the
evolution is T1's local stencil (genesis.models.gpe_local, unchanged).

Recorded every 10 time units: T1's measures (nbar, vortex plaquette fraction, flow, windings) and
band = rms amplitude of the growing band (FFT, orthonormal), out = rms of the rest.

    python run.py --start white|coloured|linear --dim 3 --n 48 --seed S --T 3000 --out DIR
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from genesis.models import gpe_local  # noqa: E402
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("t1_run", HERE.parent / "20261215-torus-vs-box" / "run.py")
t1 = importlib.util.module_from_spec(_spec)  # T1's measures and stepper, unchanged
_spec.loader.exec_module(t1)


def growing_mask(shape, mu):
    ks = np.meshgrid(*[2 * np.pi * np.fft.fftfreq(n) for n in shape], indexing="ij")
    e = 0.5 * sum(2 - 2 * np.cos(k) for k in ks)
    return e < mu


def bands(psi, mask):
    f = np.fft.fftn(psi, norm="ortho")
    a = np.abs(f) ** 2
    return float(np.sqrt(a[mask].mean())), float(np.sqrt(a[~mask].mean()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", choices=["white", "coloured", "linear"], required=True)
    ap.add_argument("--dim", type=int, choices=[2, 3], required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--T", type=float, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()

    p = dict(gpe_local.DEFAULTS)
    if a.start == "linear":
        p["g"] = 0.0
    shape = (a.n,) * a.dim
    psi = gpe_local.make_initial(shape, np.random.default_rng(a.seed), p)
    mask = growing_mask(shape, p["mu"])
    if a.start != "white":
        norm0 = np.sum(np.abs(psi) ** 2)
        f = np.fft.fftn(psi)
        f[mask] = 0.0
        psi = np.fft.ifftn(f)
        psi *= np.sqrt(norm0 / np.sum(np.abs(psi) ** 2))
    init_hash = hashlib.sha256(psi.tobytes()).hexdigest()
    step = t1.make_stepper("torus", p)
    dt = p["dt"]
    n_steps, every = int(round(a.T / dt)), int(round(10.0 / dt))
    rec = {k: [] for k in ("t", "nbar", "vort", "ndef", "flow", "band", "out")}
    wind = []
    for i in range(n_steps + 1):
        if i % every == 0:
            if not np.all(np.isfinite(psi)):
                raise SystemExit("non-finite field")
            v, nd_, _ = t1.vortex_measure(psi, "torus")
            b, o = bands(psi, mask)
            for k, val in (("t", i * dt), ("nbar", float(np.mean(np.abs(psi) ** 2))), ("vort", v),
                           ("ndef", nd_), ("flow", t1.flow_energy(psi, "torus")), ("band", b), ("out", o)):
                rec[k].append(val)
            wind.append(t1.windings(psi))
        if i < n_steps:
            psi = step(psi)
    a.out.mkdir(parents=True, exist_ok=True)
    name = f"{a.start}-{a.dim}d-n{a.n}-s{a.seed}"
    np.savez_compressed(a.out / f"{name}.npz", **{k: np.array(v) for k, v in rec.items()},
                        wind=np.array([[w[0] for w in ww] for ww in wind]),
                        wfrac=np.array([[w[1] for w in ww] for ww in wind]))
    meta = {"start": a.start, "dim": a.dim, "n": a.n, "seed": a.seed, "T": a.T, "params": p,
            "growing_modes": int(mask.sum()), "init_sha256": init_hash,
            "final_sha256": hashlib.sha256(psi.tobytes()).hexdigest()}
    (a.out / f"{name}.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
