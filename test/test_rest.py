"""Regression coverage for REST's numeric backend dependencies."""
import math

import numpy as np
import pytest

import pysolar
from pysolar import numeric, rest


@pytest.fixture(autouse=True)
def restore_backend():
    previous = numeric.current_mod
    yield
    getattr(pysolar, 'use_' + previous)()


@pytest.mark.parametrize('backend', ['math', 'numpy'])
@pytest.mark.parametrize('band,expected', [
    ('high-frequency', 0.5444741),
    ('low-frequency', 1.03807565808152),
])
def test_effective_wavelength_without_turbidity(backend, band, expected):
    getattr(pysolar, 'use_' + backend)()
    # With beta zero, log(1 + ma * beta) is zero in the REST expression.
    assert rest.get_effective_aerosol_wavelength(band, 2., 1.3, 0.) == pytest.approx(expected)


def test_log_follows_backend_switches():
    for _ in range(2):
        pysolar.use_math()
        scalar = numeric.log(2.)
        assert type(scalar) is float
        assert scalar == math.log(2.)
        expected = [rest.get_effective_aerosol_wavelength(
            'high-frequency', mass, 1.3, 0.1) for mass in [1., 2., 5.]]
        pysolar.use_numpy()
        np.testing.assert_allclose(numeric.log(np.array([1., math.e])), [0., 1.])
        np.testing.assert_allclose(rest.get_effective_aerosol_wavelength(
            'high-frequency', np.array([1., 2., 5.]), 1.3, 0.1), expected)
