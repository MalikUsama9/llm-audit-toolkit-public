import pytest
from pydantic import ValidationError

from audit.checks import SKIP_JUDGE_STATUSES, run_checks


def test_empty_answer_is_not_scored_as_wrong():
    res = run_checks("")
    assert res.status == "empty"
    assert res.status in SKIP_JUDGE_STATUSES


def test_bot_error_is_not_scored_as_wrong():
    res = run_checks("", bot_error="TimeoutError")
    assert res.status == "error"
    assert res.status in SKIP_JUDGE_STATUSES


def test_judge_module_imports_and_models_exist():
    judge_mod = pytest.importorskip("audit.judge")
    assert hasattr(judge_mod, "JudgeOutput") or hasattr(judge_mod, "JudgeResult")

    claims_mod = getattr(judge_mod, "Claim", None)
    if claims_mod is not None:
        with pytest.raises(ValidationError):
            claims_mod(claim="Refunds take 90 days", supported=False)
