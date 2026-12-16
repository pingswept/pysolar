import datetime
import math
import warnings

import numpy as np
import pytest

from pysolar import util


def test_clear_index_nighttime_scalar_and_array_without_warning():
    # Midnight UTC at (1.0, 1.0) is nighttime, so extraterrestrial_irrad == 0.0
    night = datetime.datetime(2000, 1, 1, 0, 0, 0, tzinfo=datetime.timezone.utc)
    assert util.extraterrestrial_irrad(1.0, 1.0, night) == 0.0

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        kt_scalar = util.clear_index(0.0, 1.0, 1.0, night)
        kt_array = util.clear_index(np.asarray([0, 0]), 1.0, 1.0, night)
        kt_array_2d = util.clear_index(np.zeros((2, 3)), 1.0, 1.0, night)
        kt_np_scalar = util.clear_index(np.float64(0.0), 1.0, 1.0, night)

    divide_warnings = [w for w in caught if issubclass(w.category, RuntimeWarning)]
    assert not divide_warnings, [str(w.message) for w in divide_warnings]

    assert math.isnan(kt_scalar)
    assert math.isnan(kt_np_scalar)
    assert isinstance(kt_array, np.ndarray)
    assert kt_array.shape == (2,)
    assert np.all(np.isnan(kt_array))
    assert kt_array_2d.shape == (2, 3)
    assert np.all(np.isnan(kt_array_2d))


def test_clear_index_daytime_unchanged():
    noon = datetime.datetime(2020, 6, 20, 12, 0, 0, tzinfo=datetime.timezone.utc)
    extr = util.extraterrestrial_irrad(1.0, 1.0, noon)
    assert extr > 0.0
    assert util.clear_index(500.0, 1.0, 1.0, noon) == pytest.approx(500.0 / extr)
    np.testing.assert_allclose(
        util.clear_index(np.array([0.0, 500.0]), 1.0, 1.0, noon),
        np.array([0.0, 500.0 / extr]),
    )
