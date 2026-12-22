"""Both fuel-lattice engines reproduce the exact stationary state of a 3x3 box (all 314,928 states)."""
import importlib.util
import shutil
from pathlib import Path

import numpy as np
import pytest

F = Path(__file__).resolve().parents[1] / "research/campaigns/20261108-local-reactive-fuel/exact_check.py"
spec = importlib.util.spec_from_file_location("fuel_exact_check", F)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


@pytest.mark.skipif(shutil.which("g++") is None, reason="needs g++")
@pytest.mark.parametrize("engine", check.ENGINES)
def test_engine_matches_the_exact_solution(engine, tmp_path):
    mean, err = check.simulate(engine, range(101, 141), 20000, tmp_path)
    exact = np.array([check.EXACT[k] for k in check.KEYS])
    assert (np.abs(mean - exact) < 5 * err).all(), (mean, exact, err)
    assert (err < .05 * exact).all()  # the comparison can see a 25% error in the smallest number
