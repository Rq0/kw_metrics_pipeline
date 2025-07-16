from datetime import datetime, timezone

import pytest

from simulator import PhotovoltaicSimulator, NoiseGenerator


@pytest.mark.parametrize("event_datetime,expected", [
    (datetime(2025, 1, 1, 2, 0, 0, tzinfo=timezone.utc), 0.0),  # Night
    (datetime(2025, 1, 1, 6, 30, 0, tzinfo=timezone.utc), 0.075),  # Sunrise
    (datetime(2025, 1, 1, 8, 0, 0, tzinfo=timezone.utc), pytest.approx(0.0, abs=0.5)),  # Sunrise end
    (datetime(2025, 1, 1, 14, 0, 0, tzinfo=timezone.utc), pytest.approx(3.25, abs=0.5)),  # Midday
    (datetime(2025, 1, 1, 20, 30, 0, tzinfo=timezone.utc), pytest.approx(0.1, abs=0.3)),  # Sunset
    (datetime(2025, 1, 1, 22, 0, 0, tzinfo=timezone.utc), 0.0),  # Evening
])
def test_pv_value_kw(event_datetime, expected):
    result = PhotovoltaicSimulator.get_pv_value_kw(event_datetime)
    assert result == expected


def test_outside_noise_window():
    assert NoiseGenerator.get(10.0) == 0.0
    assert NoiseGenerator.get(18.0) == 0.0


def test_noise_consistency_within_5_min():
    t1 = 13.0
    t2 = 13.05
    val1 = NoiseGenerator.get(t1)
    val2 = NoiseGenerator.get(t2)
    assert val1 == val2


def test_noise_refresh_after_5_min():
    t1 = 13.0
    t2 = 13.2
    NoiseGenerator.cached_noise_time = 0
    val1 = NoiseGenerator.get(t1)
    val2 = NoiseGenerator.get(t2)
    assert val1 != val2
