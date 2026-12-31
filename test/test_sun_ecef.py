import datetime
import math

import pytest

import pysolar
from pysolar import numeric, solar, solartime
from pysolar.tzinfo_check import NoTimeZoneInfoError


UTC = datetime.timezone.utc


@pytest.mark.parametrize("backend", ["math", "numpy"])
def test_sun_ecef_spa_example(backend, monkeypatch):
    # Reda & Andreas, NREL/TP-560-34302, Table A5.1. Use the report's
    # delta T to reproduce both UT and TT instead of the monthly estimate.
    delta_t = 67.0
    monkeypatch.setattr(solartime, "get_delta_t", lambda when: delta_t)
    ut = datetime.datetime(2003, 10, 17, 19, 30, 30, tzinfo=UTC)
    # This offset constructs a test input for the example, not a measured UT1-UTC.
    correction = delta_t - solartime.tt_offset - solartime.get_leap_seconds(ut)
    when = ut + datetime.timedelta(seconds=correction)
    previous = numeric.current_mod
    try:
        getattr(pysolar, "use_" + backend)()
        x, y, z = solar.get_sun_ecef(when)
    finally:
        getattr(pysolar, "use_" + previous)()

    # H is the geocentric hour angle at the example site's longitude.
    # Recover the direction and distance independently of the Cartesian axes.
    longitude = math.degrees(math.atan2(y, x))
    latitude = math.degrees(math.atan2(z, math.hypot(x, y)))
    assert longitude == pytest.approx(-105.1786 - 11.105900, abs=1e-5)
    assert latitude == pytest.approx(-9.31434, abs=1e-5)
    assert math.hypot(x, y, z) == pytest.approx(0.9965422974 * 149597870700, rel=1e-9)


@pytest.mark.parametrize("month, north", [(6, True), (12, False)])
def test_earth_fixed_axes(month, north):
    # At 06:00 UTC the Sun is near 90 E. At noon it is near Greenwich.
    day = datetime.datetime(2020, month, 21, tzinfo=UTC)
    morning = solar.get_sun_ecef(day + datetime.timedelta(hours=6))
    noon = solar.get_sun_ecef(day + datetime.timedelta(hours=12))
    evening = solar.get_sun_ecef(day + datetime.timedelta(hours=18))
    assert morning[1] > abs(morning[0])
    assert noon[0] > abs(noon[1])
    assert evening[1] < -abs(evening[0])
    assert (noon[2] > 0) == north


def test_sun_ecef_same_instant_across_date_boundary():
    utc = datetime.datetime(2017, 1, 1, 0, 15, tzinfo=UTC)
    local = utc.astimezone(datetime.timezone(datetime.timedelta(hours=-7)))
    assert solar.get_sun_ecef(when=local) == solar.get_sun_ecef(utc)


def test_sun_ecef_requires_timezone():
    with pytest.raises(NoTimeZoneInfoError):
        solar.get_sun_ecef(datetime.datetime(2020, 6, 21, 12))
