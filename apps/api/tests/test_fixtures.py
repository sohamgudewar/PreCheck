from app.domain.extractor import MockDocumentExtractor
from app.domain.fixtures import corrected_application, seeded_failing_application


def test_seeded_fixture_is_fully_synthetic_and_deterministic() -> None:
    first = seeded_failing_application()
    second = seeded_failing_application()

    assert first == second
    assert first.applicant_name == "Rahul Patil"
    assert "supporting_proof" not in first.documents


def test_mock_extractor_returns_structured_fixture_without_external_services() -> None:
    document = corrected_application().documents["identity"]
    extraction = MockDocumentExtractor().extract(document)

    assert extraction.extractor_name == "mock-fixture-extractor"
    assert extraction.document.fields["name"] == "Rahul Patil"
