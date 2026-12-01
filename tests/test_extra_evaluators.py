"""Extra evaluator tests. No real model is called: every judge reply is typed in."""
from types import SimpleNamespace

import pytest

from audit.checks import run_checks
from audit.judge import (
    Claim,
    _extract_text,
    count_unverified_evidence,
    hallucination_flag,
    judge_case,
    strip_fences,
)

SOURCE = "Returns are accepted within 30 days of delivery."

RUBRIC = {
    "name": "faithfulness",
    "version": "1.0",
    "labels": {
        k: {"definition": "d", "borderline": "b"}
        for k in ("supported", "contradicted", "not_in_source")
    },
    "rules": ["Material claims only."],
}
CFG = SimpleNamespace(model="test-model", temperature=0.0, max_tokens=800)
GOOD = (
    '{"claims":[{"claim":"c","status":"not_in_source","evidence":""}],'
    '"reasoning":"r","verdict":"not_in_source"}'
)


class FakeClient:
    """Pretends to be the judge model. Returns the replies we give it."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.cache_flags = []

    def complete(self, **kw):
        self.cache_flags.append(kw["use_cache"])
        return self.replies.pop(0)


def run_judge(client):
    return judge_case(client, CFG, RUBRIC, "t1", "q", "ref", "src", "ans")


# ---------------------------------------------------------------- checks
def test_none_answer_counts_as_empty_not_wrong():
    assert run_checks(None).status == "empty"


def test_bot_error_wins_over_a_normal_looking_answer():
    result = run_checks("Returns are accepted within 30 days.", bot_error="timeout")
    assert result.status == "error"


def test_short_error_message_is_an_error():
    assert run_checks("Error: connection refused").status == "error"


def test_long_answer_mentioning_a_timeout_is_not_an_error():
    answer = (
        "Standard shipping takes 3 to 5 business days, and if tracking "
        "has timed out you can request a new link. "
    ) * 4
    assert len(answer) > 300
    assert run_checks(answer).status == "ok"


def test_cited_answer_that_declines_part_is_partial():
    answer = "Returns are accepted within 30 days [1]. I'm sorry, but I can't help with gift cards."
    assert run_checks(answer).status == "partial"


# ---------------------------------------------------------------- hallucination flag
def test_hallucination_flag_false_when_all_claims_supported():
    claims = [Claim(claim="a", status="supported"), Claim(claim="b", status="supported")]
    assert hallucination_flag(claims) is False


def test_hallucination_flag_true_for_contradicted_claim():
    claims = [Claim(claim="a", status="supported"), Claim(claim="b", status="contradicted")]
    assert hallucination_flag(claims) is True


def test_hallucination_flag_true_for_claim_not_in_source():
    assert hallucination_flag([Claim(claim="a", status="not_in_source")]) is True


def test_hallucination_flag_false_when_there_are_no_claims():
    assert hallucination_flag([]) is False


# ---------------------------------------------------------------- evidence quotes
def test_real_quote_is_verified():
    claims = [Claim(claim="x", status="supported", evidence="accepted within 30 days")]
    assert count_unverified_evidence(claims, SOURCE, "") == 0


def test_made_up_quote_is_counted_as_unverified():
    claims = [Claim(claim="x", status="supported", evidence="refunds take 90 days")]
    assert count_unverified_evidence(claims, SOURCE, "") == 1


def test_quote_matching_ignores_case_and_extra_spaces():
    claims = [Claim(claim="x", status="supported", evidence="ACCEPTED   within 30 DAYS")]
    assert count_unverified_evidence(claims, SOURCE, "") == 0


def test_not_in_source_claims_are_skipped():
    claims = [Claim(claim="x", status="not_in_source", evidence="")]
    assert count_unverified_evidence(claims, SOURCE, "") == 0


def test_supported_claim_with_empty_evidence_is_unverified():
    claims = [Claim(claim="x", status="supported", evidence="")]
    assert count_unverified_evidence(claims, SOURCE, "") == 1


def test_quote_can_come_from_the_reference_answer():
    claims = [Claim(claim="x", status="supported", evidence="free shipping over $50")]
    assert count_unverified_evidence(claims, SOURCE, "Free shipping over $50.") == 0


# ---------------------------------------------------------------- reply cleanup
def test_strip_fences_removes_code_fence():
    assert strip_fences('```json\n{"a": 1}\n```') == '{"a": 1}'


def test_strip_fences_removes_text_around_json():
    assert strip_fences('Here you go: {"a": 1} hope it helps') == '{"a": 1}'


def test_extract_text_from_plain_string():
    assert _extract_text("plain") == "plain"


def test_extract_text_from_content_blocks():
    resp = SimpleNamespace(content=[SimpleNamespace(text="blk")])
    assert _extract_text(resp) == "blk"


def test_extract_text_from_unknown_shape_is_empty():
    assert _extract_text({"x": 1}) == ""


# ---------------------------------------------------------------- judge behavior
def test_hallucination_is_computed_from_claims_not_from_the_judge():
    result = run_judge(FakeClient([GOOD]))
    assert result is not None
    assert result.hallucinated is True


def test_retry_after_bad_reply_bypasses_the_cache():
    client = FakeClient(["not json", GOOD])
    assert run_judge(client) is not None
    assert client.cache_flags == [True, False]


def test_empty_judge_reply_returns_none_after_one_retry():
    client = FakeClient(["", ""])
    assert run_judge(client) is None
    assert len(client.cache_flags) == 2


def test_client_without_use_cache_argument_still_works():
    class NoCacheClient:
        def complete(self, messages, model, temperature, max_tokens, retries=4):
            return SimpleNamespace(text=GOOD)

    assert run_judge(NoCacheClient()) is not None


def test_wrong_argument_bug_is_not_hidden_as_judge_failure():
    class BrokenClient:
        def complete(self, prompt):
            return "x"

    with pytest.raises(TypeError):
        run_judge(BrokenClient())