from datetime import date

from app.domain.models import ApplicationEvidence, ExtractedDocument
from app.domain.services import FARMER_SERVICE_ID, SCHOLARSHIP_SERVICE_ID, SERVICE_ID

REFERENCE_DATE = date(2026, 8, 29)


def _document(key: str, document_type: str, *, fields: dict[str, object], confidence: float = 0.98, readable: bool = True, processing_status: str = "processed") -> ExtractedDocument:
    return ExtractedDocument(key, document_type, fields, confidence, readable, processing_status)


def seeded_failing_application(service_id: str = SCHOLARSHIP_SERVICE_ID) -> ApplicationEvidence:
    if service_id == FARMER_SERVICE_ID:
        return seeded_failing_farmer_application()
    if service_id != SCHOLARSHIP_SERVICE_ID:
        raise KeyError(f"Unknown demo fixture service: {service_id}")
    return ApplicationEvidence(
        service_id=service_id, applicant_name="Rahul Patil", applicant_date_of_birth=date(2002, 6, 14), declared_annual_income=180_000, income_limit=250_000,
        required_documents=("identity", "income_certificate", "bank_proof", "supporting_proof"), reference_date=REFERENCE_DATE,
        documents={
            "identity": _document("identity", "identity_proof", fields={"name": "Rahul S Patil", "date_of_birth": date(2002, 6, 14)}),
            "income_certificate": _document("income_certificate", "income_certificate", fields={"name": "Rahul Sunil Patil", "annual_income": 180_000, "expiry_date": date(2025, 6, 13)}),
            "bank_proof": _document("bank_proof", "bank_statement", fields={"account_holder_name": "Rahul S. Patil"}),
        },
    )


def seeded_failing_farmer_application() -> ApplicationEvidence:
    return ApplicationEvidence(
        service_id=FARMER_SERVICE_ID, applicant_name="Sunita Jadhav", applicant_date_of_birth=date(1985, 2, 18), declared_annual_income=0, income_limit=10_000_000,
        required_documents=("identity", "farmer_id", "land_record", "eight_a", "bank_proof", "equipment_quote", "testing_certificate"), reference_date=REFERENCE_DATE,
        documents={
            "identity": _document("identity", "aadhaar_card", fields={"name": "Sunita Jadhav", "date_of_birth": date(1985, 2, 18)}),
            "farmer_id": _document("farmer_id", "agristack_farmer_id", fields={"farmer_id": "MH-DEMO-4821", "land_linked": True}),
            "land_record": _document("land_record", "seven_twelve_extract", fields={"name": "Sunita Suresh Jadhav", "issue_date": date(2025, 10, 1), "district": "Nashik"}),
            "eight_a": _document("eight_a", "eight_a_extract", fields={"name": "Sunita Jadhav", "issue_date": date(2026, 6, 4)}),
            "bank_proof": _document("bank_proof", "bank_statement", fields={"account_holder_name": "Sunita S. Jadhav", "aadhaar_linked": True}),
            "equipment_quote": _document("equipment_quote", "equipment_quotation", fields={"equipment": "Power tiller", "vendor": "Demo Agri Tools"}),
        },
    )


def corrected_application(service_id: str = SCHOLARSHIP_SERVICE_ID) -> ApplicationEvidence:
    evidence = seeded_failing_application(service_id)
    documents = dict(evidence.documents)
    if service_id == FARMER_SERVICE_ID:
        documents["land_record"] = _document("land_record", "seven_twelve_extract", fields={"name": "Sunita Jadhav", "issue_date": date(2026, 7, 15), "district": "Nashik"})
        documents["bank_proof"] = _document("bank_proof", "bank_statement", fields={"account_holder_name": "Sunita Jadhav", "aadhaar_linked": True})
        documents["testing_certificate"] = _document("testing_certificate", "equipment_testing_certificate", fields={"agency": "Demo approved testing agency", "equipment": "Power tiller"})
    else:
        documents["identity"] = _document("identity", "identity_proof", fields={"name": "Rahul Patil", "date_of_birth": date(2002, 6, 14)})
        documents["income_certificate"] = _document("income_certificate", "income_certificate", fields={"name": "Rahul Patil", "annual_income": 180_000, "expiry_date": date(2027, 6, 13)})
        documents["bank_proof"] = _document("bank_proof", "bank_statement", fields={"account_holder_name": "Rahul Patil"})
        documents["supporting_proof"] = _document("supporting_proof", "caste_certificate", fields={"category": "Scheduled Caste", "issuing_state": "Maharashtra"})
    return ApplicationEvidence(**{**evidence.__dict__, "documents": documents})


def fixture_application(name: str, service_id: str = SCHOLARSHIP_SERVICE_ID) -> ApplicationEvidence:
    if name == "failing":
        return seeded_failing_application(service_id)
    if name == "corrected":
        return corrected_application(service_id)
    raise KeyError(f"Unknown demo fixture: {name}")
