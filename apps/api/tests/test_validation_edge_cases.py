from datetime import date

from app.domain.fixtures import corrected_application
from app.domain.models import ExtractedDocument, Outcome
from app.domain.validation import validate_application


def test_wrong_document_type_fails() -> None:
    evidence = corrected_application()
    documents = dict(evidence.documents)
    documents["supporting_proof"] = ExtractedDocument("supporting_proof", "bank_statement", {"category": "Scheduled Caste"})
    report = validate_application(evidence.__class__(**{**evidence.__dict__, "documents": documents}))

    assert next(result for result in report.results if result.rule_id == "DOCUMENT_TYPE_MATCH").outcome == Outcome.FAIL


def test_dob_mismatch_fails() -> None:
    evidence = corrected_application()
    identity = evidence.documents["identity"]
    documents = dict(evidence.documents)
    documents["identity"] = ExtractedDocument(identity.document_key, identity.document_type, {**identity.fields, "date_of_birth": date(2001, 6, 14)})
    report = validate_application(evidence.__class__(**{**evidence.__dict__, "documents": documents}))

    assert next(result for result in report.results if result.rule_id == "DOB_MATCH").outcome == Outcome.FAIL


def test_low_confidence_extraction_fails() -> None:
    evidence = corrected_application()
    identity = evidence.documents["identity"]
    documents = dict(evidence.documents)
    documents["identity"] = ExtractedDocument(identity.document_key, identity.document_type, identity.fields, confidence=0.40)
    report = validate_application(evidence.__class__(**{**evidence.__dict__, "documents": documents}))

    assert next(result for result in report.results if result.rule_id == "EXTRACTION_CONFIDENCE").outcome == Outcome.FAIL
