from datetime import date

from app.domain.models import ApplicationEvidence, ExtractedDocument

SERVICE_ID = "citizen-benefit-application"
REFERENCE_DATE = date(2026, 8, 21)


def _document(
    key: str,
    document_type: str,
    *,
    fields: dict[str, object],
    confidence: float = 0.98,
    readable: bool = True,
    processing_status: str = "processed",
) -> ExtractedDocument:
    return ExtractedDocument(
        document_key=key,
        document_type=document_type,
        fields=fields,
        confidence=confidence,
        readable=readable,
        processing_status=processing_status,
    )


def seeded_failing_application() -> ApplicationEvidence:
    return ApplicationEvidence(
        service_id=SERVICE_ID,
        applicant_name="Rahul Patil",
        applicant_date_of_birth=date(2002, 6, 14),
        declared_annual_income=180_000,
        income_limit=250_000,
        required_documents=("identity", "income_certificate", "bank_proof", "supporting_proof"),
        reference_date=REFERENCE_DATE,
        documents={
            "identity": _document(
                "identity",
                "identity_proof",
                fields={"name": "Rahul S Patil", "date_of_birth": date(2002, 6, 14)},
            ),
            "income_certificate": _document(
                "income_certificate",
                "income_certificate",
                fields={
                    "name": "Rahul Sunil Patil",
                    "annual_income": 180_000,
                    "expiry_date": date(2025, 6, 13),
                },
            ),
            "bank_proof": _document(
                "bank_proof",
                "bank_statement",
                fields={"account_holder_name": "Rahul S. Patil"},
            ),
        },
    )


def corrected_application() -> ApplicationEvidence:
    return ApplicationEvidence(
        service_id=SERVICE_ID,
        applicant_name="Rahul Patil",
        applicant_date_of_birth=date(2002, 6, 14),
        declared_annual_income=180_000,
        income_limit=250_000,
        required_documents=("identity", "income_certificate", "bank_proof", "supporting_proof"),
        reference_date=REFERENCE_DATE,
        documents={
            "identity": _document(
                "identity",
                "identity_proof",
                fields={"name": "Rahul Patil", "date_of_birth": date(2002, 6, 14)},
            ),
            "income_certificate": _document(
                "income_certificate",
                "income_certificate",
                fields={
                    "name": "Rahul Patil",
                    "annual_income": 180_000,
                    "expiry_date": date(2027, 6, 13),
                },
            ),
            "bank_proof": _document(
                "bank_proof",
                "bank_statement",
                fields={"account_holder_name": "Rahul Patil"},
            ),
            "supporting_proof": _document(
                "supporting_proof",
                "caste_certificate",
                fields={"category": "Scheduled Caste", "issuing_state": "Maharashtra"},
            ),
        },
    )


def fixture_application(name: str) -> ApplicationEvidence:
    if name == "failing":
        return seeded_failing_application()
    if name == "corrected":
        return corrected_application()
    raise KeyError(f"Unknown demo fixture: {name}")
