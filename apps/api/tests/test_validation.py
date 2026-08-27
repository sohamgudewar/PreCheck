import pytest

from app.domain.fixtures import corrected_application, seeded_failing_application
from app.domain.models import Outcome
from app.domain.services import RULES
from app.domain.validation import validate_application


def result_for(rule_id: str, application=None):
    report = validate_application(application or corrected_application())
    return next(result for result in report.results if result.rule_id == rule_id)


@pytest.mark.parametrize("rule_id", [rule.rule_id for rule in RULES])
def test_every_rule_passes_for_corrected_fixture(rule_id: str) -> None:
    assert result_for(rule_id).outcome == Outcome.PASS


@pytest.mark.parametrize(
    ("rule_id", "expected"),
    [
        ("DOB_MATCH", Outcome.PASS),
        ("NAME_MATCH", Outcome.FAIL),
        ("CERTIFICATE_VALIDITY", Outcome.FAIL),
        ("REQUIRED_DOCUMENT_PRESENT", Outcome.FAIL),
        ("DOCUMENT_TYPE_MATCH", Outcome.PASS),
        ("DOCUMENT_READABILITY", Outcome.PASS),
        ("BANK_ACCOUNT_NAME_MATCH", Outcome.WARNING),
        ("ELIGIBILITY_INCOME_LIMIT", Outcome.PASS),
        ("EXTRACTION_CONFIDENCE", Outcome.PASS),
    ],
)
def test_seeded_fixture_has_expected_outcome(rule_id: str, expected: Outcome) -> None:
    assert result_for(rule_id, seeded_failing_application()).outcome == expected


def test_seeded_fixture_scores_58_and_blocks_submission() -> None:
    report = validate_application(seeded_failing_application())

    assert report.readiness.score == 58
    assert report.readiness.status == "NOT_READY"
    assert report.readiness.blocking_count == 3
    assert report.readiness.warning_count == 1
    assert report.readiness.passed_count == 5


def test_corrected_fixture_is_ready_at_100() -> None:
    report = validate_application(corrected_application())

    assert report.readiness.score == 100
    assert report.readiness.status == "READY_TO_SUBMIT"
    assert all(result.outcome == Outcome.PASS for result in report.results)


def test_results_are_ordered_by_failure_warning_then_pass() -> None:
    report = validate_application(seeded_failing_application())
    outcomes = [result.outcome for result in report.results]

    assert outcomes == [Outcome.FAIL, Outcome.FAIL, Outcome.FAIL, Outcome.WARNING, Outcome.PASS, Outcome.PASS, Outcome.PASS, Outcome.PASS, Outcome.PASS]
