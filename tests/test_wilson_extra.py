import pytest
from audit.reporting.stats import wilson


def test_wilson_95_of_118():
    low, high = wilson(95, 118)
    assert low == pytest.approx(0.724, abs=0.002)
    assert high == pytest.approx(0.866, abs=0.002)


def test_wilson_88_of_118():
    low, high = wilson(88, 118)
    assert low == pytest.approx(0.660, abs=0.002)
    assert high == pytest.approx(0.816, abs=0.002)


def test_wilson_interval_is_wider_with_fewer_cases():
    small_low, small_high = wilson(5, 10)
    big_low, big_high = wilson(50, 100)
    assert (small_high - small_low) > (big_high - big_low)


def test_wilson_stays_between_zero_and_one():
    for k, n in [(0, 10), (10, 10), (1, 3)]:
        low, high = wilson(k, n)
        assert -1e-9 <= low <= high <= 1 + 1e-9
