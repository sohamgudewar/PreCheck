from io import BytesIO

import pytest
from fastapi.testclient import TestClient

import app.api_state as api_state
from app.api_state import reset_store
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_store():
    reset_store()
    yield
    reset_store()


def start_demo() -> tuple[str, str]:
    response = client.post("/api/v1/demo/sessions")
    assert response.status_code == 200
    body = response.json()
    return body["session_id"], body["application_id"]


def select_all(application_id: str, corrected: bool = False) -> None:
    fixtures = {
        "identity": "identity_corrected" if corrected else "identity_mismatch",
        "income_certificate": "income_current_corrected" if corrected else "income_expired_mismatch",
        "bank_proof": "bank_corrected" if corrected else "bank_name_close",
    }
    if corrected:
        fixtures["supporting_proof"] = "supporting_document_valid"
    for document_key, fixture_key in fixtures.items():
        assert client.post(f"/api/v1/applications/{application_id}/documents/select-fixture", json={"document_key": document_key, "fixture_key": fixture_key}).status_code == 200


def test_every_read_only_and_lifecycle_endpoint() -> None:
    session_id, application_id = start_demo()
    assert client.get("/api/v1/services").status_code == 200
    assert client.get("/api/v1/services/citizen-benefit-application").status_code == 200
    assert client.get(f"/api/v1/demo/sessions/{session_id}").status_code == 200
    assert client.put(f"/api/v1/applications/{application_id}/eligibility", json={"state": "Maharashtra", "annual_income": 180000, "confirms_basic_eligibility": True}).status_code == 200
    assert client.get(f"/api/v1/applications/{application_id}/documents").status_code == 200
    assert client.delete(f"/api/v1/demo/sessions/{session_id}").status_code == 200
    assert client.get(f"/api/v1/demo/sessions/{session_id}").status_code == 404


def test_backend_happy_path_failing_then_corrected_submission() -> None:
    _, application_id = start_demo()
    select_all(application_id)
    assert client.post(f"/api/v1/applications/{application_id}/documents/process").status_code == 200
    failing = client.post(f"/api/v1/applications/{application_id}/validation-runs")
    assert failing.status_code == 200
    assert failing.json()["readiness"]["score"] == 58
    assert failing.json()["readiness"]["status"] == "NOT_READY"
    assert client.get(f"/api/v1/applications/{application_id}/validation-runs/latest").status_code == 200
    assert client.post(f"/api/v1/applications/{application_id}/submit").status_code == 409

    for document_key, fixture_key in [("identity", "identity_corrected"), ("income_certificate", "income_current_corrected"), ("bank_proof", "bank_corrected"), ("supporting_proof", "supporting_document_valid")]:
        correction = client.post(f"/api/v1/applications/{application_id}/corrections", json={"operation": "replace_fixture", "document_key": document_key, "fixture_key": fixture_key})
        assert correction.status_code == 200
    assert client.post(f"/api/v1/applications/{application_id}/documents/process").status_code == 200
    ready = client.post(f"/api/v1/applications/{application_id}/validation-runs")
    assert ready.json()["readiness"] == {"score": 100, "status": "READY_TO_SUBMIT", "blocking_count": 0, "warning_count": 0, "passed_count": 9}
    submitted = client.post(f"/api/v1/applications/{application_id}/submit")
    assert submitted.status_code == 200
    assert submitted.json()["simulated"] is True
    timeline = client.get(f"/api/v1/applications/{application_id}/timeline")
    assert timeline.status_code == 200
    assert len(timeline.json()["events"]) == 6
    assert timeline.json()["events"][-1]["message"] == "Demo processing complete"


def test_upload_rejects_unsupported_type_and_large_file() -> None:
    _, application_id = start_demo()
    accepted = client.post(f"/api/v1/applications/{application_id}/documents/upload", data={"document_key": "identity"}, files={"file": ("identity.pdf", b"%PDF-1.7 synthetic document", "application/pdf")})
    assert accepted.status_code == 200
    assert accepted.json()["status"] == "uploaded"
    unsupported = client.post(f"/api/v1/applications/{application_id}/documents/upload", data={"document_key": "identity"}, files={"file": ("notes.txt", b"hello", "text/plain")})
    assert unsupported.status_code == 415
    assert unsupported.json()["detail"]["code"] == "UNSUPPORTED_FILE_TYPE"
    mismatched = client.post(f"/api/v1/applications/{application_id}/documents/upload", data={"document_key": "identity"}, files={"file": ("identity.pdf", b"not a pdf", "application/pdf")})
    assert mismatched.status_code == 415
    assert mismatched.json()["detail"]["code"] == "UNSUPPORTED_FILE_TYPE"
    extension_mismatch = client.post(f"/api/v1/applications/{application_id}/documents/upload", data={"document_key": "identity"}, files={"file": ("identity.png", b"%PDF-1.7 synthetic document", "application/pdf")})
    assert extension_mismatch.status_code == 415
    assert extension_mismatch.json()["detail"]["code"] == "UNSUPPORTED_FILE_TYPE"
    large = client.post(f"/api/v1/applications/{application_id}/documents/upload", data={"document_key": "identity"}, files={"file": ("large.pdf", BytesIO(b"x" * (5 * 1024 * 1024 + 1)), "application/pdf")})
    assert large.status_code == 413
    assert large.json()["detail"]["code"] == "FILE_TOO_LARGE"


def test_endpoint_errors_are_stable() -> None:
    assert client.get("/api/v1/demo/sessions/00000000-0000-0000-0000-000000000000").json()["detail"]["code"] == "SESSION_NOT_FOUND"
    _, application_id = start_demo()
    assert client.get(f"/api/v1/applications/{application_id}/validation-runs/latest").status_code == 404
    wrong = client.post(f"/api/v1/applications/{application_id}/documents/select-fixture", json={"document_key": "identity", "fixture_key": "supporting_document_valid"})
    assert wrong.status_code == 422


def test_failure_matrix_processing_and_submission_recovery() -> None:
    _, application_id = start_demo()
    failed = client.post(f"/api/v1/applications/{application_id}/documents/select-fixture", json={"document_key": "identity", "fixture_key": "extraction_failure"})
    assert failed.status_code == 200
    extraction = client.post(f"/api/v1/applications/{application_id}/documents/process")
    assert extraction.status_code == 422
    assert extraction.json()["detail"]["code"] == "EXTRACTION_FAILED"

    low_confidence = client.post(f"/api/v1/applications/{application_id}/documents/select-fixture", json={"document_key": "identity", "fixture_key": "low_confidence"})
    assert low_confidence.status_code == 200
    assert client.post(f"/api/v1/applications/{application_id}/documents/process").status_code == 200
    report = client.post(f"/api/v1/applications/{application_id}/validation-runs")
    assert report.status_code == 200
    assert next(result for result in report.json()["results"] if result["rule_id"] == "EXTRACTION_CONFIDENCE")["outcome"] == "FAIL"

    select_all(application_id, corrected=True)
    assert client.post(f"/api/v1/applications/{application_id}/documents/process").status_code == 200
    assert client.post(f"/api/v1/applications/{application_id}/validation-runs").json()["readiness"]["status"] == "READY_TO_SUBMIT"
    failure = client.post(f"/api/v1/applications/{application_id}/submit", json={"simulate_failure": True})
    assert failure.status_code == 503
    assert failure.json()["detail"]["code"] == "SUBMISSION_FAILED"
    assert client.post(f"/api/v1/applications/{application_id}/submit").status_code == 200


def test_unreadable_document_fails_validation() -> None:
    _, application_id = start_demo()
    selected = client.post(f"/api/v1/applications/{application_id}/documents/select-fixture", json={"document_key": "identity", "fixture_key": "unreadable"})
    assert selected.status_code == 200
    assert client.post(f"/api/v1/applications/{application_id}/documents/process").status_code == 200
    report = client.post(f"/api/v1/applications/{application_id}/validation-runs")

    assert report.status_code == 200
    assert next(result for result in report.json()["results"] if result["rule_id"] == "DOCUMENT_READABILITY")["outcome"] == "FAIL"


def test_validation_failure_preserves_previous_report(monkeypatch: pytest.MonkeyPatch) -> None:
    _, application_id = start_demo()
    select_all(application_id)
    assert client.post(f"/api/v1/applications/{application_id}/documents/process").status_code == 200
    previous = client.post(f"/api/v1/applications/{application_id}/validation-runs")
    assert previous.json()["readiness"]["score"] == 58

    def broken_validation(_evidence):
        raise RuntimeError("simulated validation outage")

    monkeypatch.setattr(api_state, "validate_application", broken_validation)
    failed = client.post(f"/api/v1/applications/{application_id}/validation-runs")
    assert failed.status_code == 503
    assert failed.json()["detail"]["code"] == "VALIDATION_FAILED"
    latest = client.get(f"/api/v1/applications/{application_id}/validation-runs/latest")
    assert latest.status_code == 200
    assert latest.json()["readiness"]["score"] == 58


def test_security_headers_are_present() -> None:
    response = client.get("/health")

    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "no-referrer"


def test_production_settings_reject_local_cors_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("ALLOWED_ORIGINS", "http://localhost:3000")

    from app.config import Settings

    with pytest.raises(ValueError):
        Settings()
