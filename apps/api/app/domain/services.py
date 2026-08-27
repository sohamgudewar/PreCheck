from dataclasses import dataclass

from app.domain.models import RuleDefinition, Severity

SERVICE_ID = "citizen-benefit-application"


@dataclass(frozen=True)
class ServiceDefinition:
    service_id: str
    name: str
    description: str
    rules: tuple[RuleDefinition, ...]


RULES = (
    RuleDefinition("DOB_MATCH", SERVICE_ID, "Date of birth matches", "Checks the date of birth on the identity document.", Severity.INFO, "identity", ("identity.date_of_birth",), "date_match", True),
    RuleDefinition("NAME_MATCH", SERVICE_ID, "Names match", "Checks identity and income certificate names.", Severity.ERROR, "identity", ("identity.name", "income_certificate.name"), "cross_document_name_match", True),
    RuleDefinition("CERTIFICATE_VALIDITY", SERVICE_ID, "Income certificate is current", "Checks the certificate expiry date.", Severity.ERROR, "document", ("income_certificate.expiry_date",), "expiry_date", True),
    RuleDefinition("REQUIRED_DOCUMENT_PRESENT", SERVICE_ID, "Required documents are present", "Checks every mandatory document slot.", Severity.ERROR, "document", ("required_documents",), "required_documents", True),
    RuleDefinition("DOCUMENT_TYPE_MATCH", SERVICE_ID, "Document types are correct", "Checks each selected document type.", Severity.ERROR, "document", ("document.document_type",), "document_types", True),
    RuleDefinition("DOCUMENT_READABILITY", SERVICE_ID, "Documents can be read", "Checks the processing readability signal.", Severity.ERROR, "document", ("document.readable",), "readability", True),
    RuleDefinition("BANK_ACCOUNT_NAME_MATCH", SERVICE_ID, "Bank name is close", "Checks the bank account holder name.", Severity.WARNING, "bank", ("bank_proof.account_holder_name",), "fuzzy_name_match", False),
    RuleDefinition("ELIGIBILITY_INCOME_LIMIT", SERVICE_ID, "Income is within the limit", "Checks declared income against the service limit.", Severity.INFO, "eligibility", ("declared_annual_income", "income_limit"), "income_limit", True),
    RuleDefinition("EXTRACTION_CONFIDENCE", SERVICE_ID, "Document details are reliable", "Checks confidence for extracted required fields.", Severity.ERROR, "document", ("document.confidence",), "confidence", True),
)

CITIZEN_BENEFIT_APPLICATION = ServiceDefinition(
    service_id=SERVICE_ID,
    name="MahaDBT Post-Matric Scholarship PreCheck",
    description="An independent, simulated pre-submission check based on published requirements for the Government of India Post-Matric Scholarship on Maharashtra's MahaDBT portal.",
    rules=RULES,
)


def get_service(service_id: str = SERVICE_ID) -> ServiceDefinition:
    if service_id != SERVICE_ID:
        raise KeyError(f"Unknown service: {service_id}")
    return CITIZEN_BENEFIT_APPLICATION
