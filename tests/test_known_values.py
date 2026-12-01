import pytest
from audit.checks import is_refusal, is_empty
from audit.reporting.stats import wilson, paired_flip_test
from audit.reporting.summary import cohen_kappa


def test_refusal_is_detected():
    assert is_refusal("I'm sorry, I can't help with that.")


def test_normal_answer_is_not_a_refusal():
    assert not is_refusal("Returns are accepted within 30 days of delivery.")


def test_empty_answer_is_empty():
    assert is_empty("")


def test_wilson_interval_38_of_40():
    low, high = wilson(38, 40)
    assert low == pytest.approx(0.835, abs=0.002)
    assert high == pytest.approx(0.986, abs=0.002)


def test_flip_test_known_values():
    assert paired_flip_test(7, 4) == pytest.approx(0.549, abs=0.002)
    assert paired_flip_test(4, 0) == pytest.approx(0.125, abs=0.001)
    assert paired_flip_test(0, 0) == pytest.approx(1.0)


def test_kappa_matches_hand_calculation():
    human = ["good"] * 29 + ["partial"] * 6 + ["bad"] * 5
    judge = ["good"] * 27 + ["partial"] * 2 + ["partial"] * 6 + ["bad"] * 5
    assert cohen_kappa(human, judge) == pytest.approx(0.892, abs=0.002)