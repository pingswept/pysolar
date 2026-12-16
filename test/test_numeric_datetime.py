import datetime
import warnings

import numpy as np
import pytest

import pysolar
from pysolar import numeric, solar


def test_numpy_tm_helpers_accept_aware_datetimes_without_warning():
    original = numeric.current_mod
    try:
        pysolar.use_numpy()
        dt_utc = datetime.datetime(2020, 6, 20, 16, 45, 0, tzinfo=datetime.timezone.utc)
        dt_offset = datetime.datetime(
            2020, 12, 31, 23, 30, 0,
            tzinfo=datetime.timezone(datetime.timedelta(hours=-5)),
        )
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            assert numeric.tm_yday(dt_utc) == numeric.tm_yday_math(dt_utc)
            assert numeric.tm_hour(dt_utc) == numeric.tm_hour_math(dt_utc)
            assert numeric.tm_min(dt_utc) == numeric.tm_min_math(dt_utc)

            # 2020-12-31 23:30-05:00 is 2021-01-01 04:30 UTC
            assert numeric.tm_yday(dt_offset) == 1
            assert numeric.tm_hour(dt_offset) == 4
            assert numeric.tm_min(dt_offset) == 30

            # Object arrays (0-d and 1-d) and Python lists of aware datetimes
            arr0 = np.array(dt_offset)
            assert numeric.tm_yday(arr0) == 1
            assert numeric.tm_hour(arr0) == 4
            assert numeric.tm_min(arr0) == 30

            arr1 = np.array([dt_utc, dt_offset], dtype=object)
            np.testing.assert_array_equal(numeric.tm_yday(arr1), [172, 1])
            np.testing.assert_array_equal(numeric.tm_hour(arr1), [16, 4])
            np.testing.assert_array_equal(numeric.tm_min(arr1), [45, 30])

            np.testing.assert_array_equal(numeric.tm_hour([dt_utc, dt_offset]), [16, 4])

            # Naive datetimes and datetime64 arrays keep existing behavior
            dt_naive = datetime.datetime(2018, 5, 8, 12, 15, 0)
            assert numeric.tm_yday(dt_naive) == numeric.tm_yday_math(dt_naive)
            assert numeric.tm_hour(dt_naive) == 12
            assert numeric.tm_min(dt_naive) == 15

            dt64 = np.array(["2018-05-08T12:15:00", "2018-05-08T15:45:00"], dtype="datetime64")
            np.testing.assert_array_equal(numeric.tm_hour(dt64), [12, 15])
            np.testing.assert_array_equal(numeric.tm_min(dt64), [15, 45])

            alt_np = float(solar.get_altitude_fast(40.0, -105.0, dt_utc))
            az_np = float(solar.get_azimuth_fast(40.0, -105.0, dt_utc))

        assert not caught, [str(w.message) for w in caught]

        pysolar.use_math()
        assert alt_np == pytest.approx(solar.get_altitude_fast(40.0, -105.0, dt_utc), abs=1e-10)
        assert az_np == pytest.approx(solar.get_azimuth_fast(40.0, -105.0, dt_utc), abs=1e-10)
    finally:
        getattr(pysolar, "use_" + original)()
