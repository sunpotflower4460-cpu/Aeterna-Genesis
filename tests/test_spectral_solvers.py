"""Regression tests for the numerical faults found in the 2026-12-22 audit (docs/reports/2026-12-22-solver-audit.md)."""
import numpy as np
import pytest

from core.fft import keep_real
from genesis.diagnostics.topology_betti import betti3d
from genesis.models import boussinesq_rb as rb
from genesis.models import cgl_local, model_h
from genesis.models import swift_hohenberg_quadratic as sq
from genesis.models.boussinesq_flux_heated import FluxHeatedBouss
from genesis.models.boussinesq_rb_3d import RB3D


def imaginary(F, axes):
    g = np.fft.ifftn(F, axes=axes)
    return np.abs(g.imag).max() / np.abs(g.real).max()


def test_keep_real_is_the_real_part_and_leaves_real_fields_alone():
    rng = np.random.default_rng(0)
    for shape, axes in (((8, 5), (0,)), ((8, 6), (0, 1)), ((6, 8, 3), (0, 1))):
        f = rng.standard_normal(shape) + 1j * rng.standard_normal(shape)
        assert np.allclose(keep_real(np.fft.fftn(f, axes=axes), axes), np.fft.fftn(f.real, axes=axes), atol=1e-12)


def test_no_hidden_imaginary_part_grows():
    # a planted imaginary part must be gone after one step; before the fix it was amplified without limit
    a, b, c = rb.Bouss(16, 16, 5000.0), FluxHeatedBouss(16, 16, 2000.0, 20.0), model_h.ModelH(16, L=16.0)
    for s in (a, b):
        s.th = s.th + 1e-3j * np.fft.fft(np.ones(s.th.shape) * np.cos(2 * np.pi * np.arange(16) / 16)[:, None], axis=0)
        s.step(1e-4)
        assert imaginary(s.th, (0,)) < 1e-12
    c.phih = c.phih + 1e-3j * np.fft.fft2(np.random.default_rng(1).standard_normal((16, 16)))
    c.step(0.04)
    assert imaginary(c.phih, (0, 1)) < 1e-12


def test_2d_nusselt_estimates_agree_and_do_not_depend_on_the_grid():
    nu = []
    for n in (16, 24):
        s, t = rb.Bouss(n, n, 1000.0, noise_amplitude=0.1), 0.0
        while t < 6.0:
            dt = s.cfl_dt()
            s.step(dt)
            t += dt
        assert s.nusselt_flux() == pytest.approx(s.nusselt_dissipation(), abs=1e-4)
        nu.append(s.nusselt_flux())
    assert nu[0] == pytest.approx(nu[1], abs=1e-3)
    assert nu[1] == pytest.approx(1.7386, abs=1e-3)


def test_3d_vertical_derivatives_and_energy_neutral_advection():
    s = RB3D(12, 10, 1000.0, seed=1)
    z = (np.arange(s.Pz) + 0.5) / s.Pz
    for m in (1, 2, 5):
        C = np.zeros((12, 12, 10), complex)
        C[0, 0, m - 1] = 144.0
        assert np.allclose(s._dz_fine_s(C)[0, 0], m * np.pi * np.cos(m * np.pi * z), atol=1e-10)
        C = np.zeros((12, 12, 10), complex)
        C[0, 0, m] = 144.0
        assert np.allclose(s._dz_fine_c(C)[0, 0], -m * np.pi * np.sin(m * np.pi * z), atol=1e-10)
    rng = np.random.default_rng(0)
    smooth_s, smooth_c = np.exp(-s.Ksin2 / 60), np.exp(-s.Kcos2 / 60)
    s.u, s.v = (s._killny(s._fwd_c(rng.standard_normal((12, 12, 10))) * smooth_c) for _ in range(2))
    s.w, s.th = s._killny(s._fwd_s(rng.standard_normal((12, 12, 10))) * smooth_s), 0 * s.th
    s.project()
    Ru, Rv, Rw, _ = s.rhs()
    u, v, w = s.velocity()
    power = u * s._grid_c(Ru) + v * s._grid_c(Rv) + w * s._grid_s(Rw)
    assert abs(power.mean()) < 1e-10 * np.abs(power).mean()


@pytest.mark.slow
def test_3d_convection_above_onset_is_steady_and_matches_2d():
    s, t = RB3D(8, 8, 1000.0, noise_amplitude=0.1), 0.0      # used to blow up at t = 0.9
    while t < 8.0:
        dt = s.cfl_dt(cfl=0.4)
        s.step(dt)
        t += dt
    assert s.finite()
    assert s.nusselt_flux() == pytest.approx(1.7386, abs=0.02)


def test_voxels_touching_at_an_edge_or_corner_make_no_tunnel():
    for other in ((2, 2, 1), (2, 2, 2)):
        m = np.zeros((4, 4, 4), bool)
        m[1, 1, 1] = m[other] = True
        b = betti3d(m)
        assert (b["b0"], b["b1"], b["b2"]) == (1, 0, 0)


def test_explicit_steps_are_refused_or_kept_inside_their_bound():
    b = 20.0
    lam = 12.0
    assert cgl_local.stable_dt(3, b) < 2.0 * (lam - 1.0) / ((lam - 1.0) ** 2 + (b * lam) ** 2)
    with pytest.raises(ValueError):
        sq.step(np.zeros((8, 8, 8)), sq.DEFAULTS)
    sq.step(np.zeros((8, 8)), sq.DEFAULTS)
