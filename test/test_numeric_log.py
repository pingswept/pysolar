import math as stdmath

import numpy as np
import pytest

import pysolar
from pysolar import numeric, rest


@pytest.mark.parametrize("backend", ["math", "numpy"])
def test_numeric_log_available_in_both_backends(backend):
    previous = numeric.current_mod
    try:
        getattr(pysolar, f"use_{backend}")()
        assert numeric.log(stdmath.e) == pytest.approx(1.0)
        for band in ("high-frequency", "low-frequency"):
            wl = rest.get_effective_aerosol_wavelength(band, 1.5, 1.3, 0.1)
            assert wl > 0.0
    finally:
        getattr(pysolar, f"use_{previous}")()


def test_numeric_log_numpy_array():
    previous = numeric.current_mod
    try:
        pysolar.use_numpy()
        arr = np.array([1.0, stdmath.e, stdmath.e ** 2])
        np.testing.assert_allclose(numeric.log(arr), [0.0, 1.0, 2.0])
    finally:
        getattr(pysolar, f"use_{previous}")()
