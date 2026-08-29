from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)
FARMER_SERVICE_ID = "mahadbt-farm-mechanization"


def test_services_include_farmer_subsidy() -> None:
    response = client.get("/api/v1/services")
    assert response.status_code == 200
    assert {service["service_id"] for service in response.json()["services"]} == {
        "citizen-benefit-application",
        FARMER_SERVICE_ID,
    }


def test_farmer_demo_blocks_then_recovers() -> None:
    session_response = client.post(f"/api/v1/demo/sessions?service_id={FARMER_SERVICE_ID}")
    assert session_response.status_code == 200
    session = session_response.json()
    assert session["applicant"]["name"] == "Sunita Jadhav"
    assert session["service_id"] == FARMER_SERVICE_ID

    application_id = session["application_id"]
    eligibility = client.put(
        f"/api/v1/applications/{application_id}/eligibility",
        json={"state": "Maharashtra", "annual_income": 0, "category_eligible": True, "confirms_basic_eligibility": True},
    )
    assert eligibility.status_code == 200

    report = client.post(f"/api/v1/applications/{application_id}/validation-runs").json()
    assert report["readiness"]["score"] == 58
    assert report["readiness"]["blocking_count"] == 3
    assert {result["rule_id"] for result in report["results"] if result["outcome"] == "FAIL"} == {
        "LAND_NAME_MATCH",
        "LAND_RECORD_FRESHNESS",
        "REQUIRED_DOCUMENT_PRESENT",
    }
    assert client.post(f"/api/v1/applications/{application_id}/submit").status_code == 409

    for document_key, fixture_key in (
        ("land_record", "farmer_land_record_current"),
        ("bank_proof", "farmer_bank_corrected"),
        ("testing_certificate", "farmer_testing_certificate"),
    ):
        correction = client.post(
            f"/api/v1/applications/{application_id}/corrections",
            json={"operation": "replace_fixture", "document_key": document_key, "fixture_key": fixture_key},
        )
        assert correction.status_code == 200

    corrected = client.post(f"/api/v1/applications/{application_id}/validation-runs").json()
    assert corrected["readiness"]["score"] == 100
    assert corrected["readiness"]["status"] == "READY_TO_SUBMIT"
    assert client.post(f"/api/v1/applications/{application_id}/submit").status_code == 200
