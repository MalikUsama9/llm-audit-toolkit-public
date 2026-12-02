from audit.checks import is_empty, is_error, is_refusal, run_checks


def test_refusal_is_detected():
    assert is_refusal("I'm sorry, I can't help with that.") is True


def test_curly_apostrophe_refusal_is_detected():
    assert is_refusal("I\u2019m sorry, I don\u2019t have enough context to answer that.") is True


def test_normal_answer_is_not_a_refusal():
    assert is_refusal("Returns are accepted within 30 days of delivery.") is False


def test_empty_answer_is_not_a_refusal():
    assert is_empty("") is True
    assert is_refusal("") is False


def test_error_answer_is_detected_as_error():
    assert is_error("Error: connection timed out after 30s") is True
    res = run_checks("Error: connection timed out after 30s")
    assert res.status == "error"


def test_cited_partial_answer_is_marked_partial():
    res = run_checks(
        "Shipping takes 2-3 business days [1], though I cannot answer custom freight rates."
    )
    assert res.status == "partial"
    assert res.has_citation is True
