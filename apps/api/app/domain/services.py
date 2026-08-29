from dataclasses import dataclass

from app.domain.models import RuleDefinition, Severity

SCHOLARSHIP_SERVICE_ID = "citizen-benefit-application"
FARMER_SERVICE_ID = "mahadbt-farm-mechanization"
SERVICE_ID = SCHOLARSHIP_SERVICE_ID


@dataclass(frozen=True)
class ServiceDefinition:
    service_id: str
    name: str
    description: str
    rules: tuple[RuleDefinition, ...]
    expected_document_types: dict[str, str]


SCHOLARSHIP_RULES = (
    RuleDefinition("DOB_MATCH", SCHOLARSHIP_SERVICE_ID, "Date of birth matches", "Checks the date of birth on the identity document.", Severity.INFO, "identity", ("identity.date_of_birth",), "date_match", True),
    RuleDefinition("NAME_MATCH", SCHOLARSHIP_SERVICE_ID, "Names match", "Checks identity and income certificate names.", Severity.ERROR, "identity", ("identity.name", "income_certificate.name"), "cross_document_name_match", True),
    RuleDefinition("CERTIFICATE_VALIDITY", SCHOLARSHIP_SERVICE_ID, "Income certificate is current", "Checks the certificate expiry date.", Severity.ERROR, "document", ("income_certificate.expiry_date",), "expiry_date", True),
    RuleDefinition("REQUIRED_DOCUMENT_PRESENT", SCHOLARSHIP_SERVICE_ID, "Required documents are present", "Checks every mandatory document slot.", Severity.ERROR, "document", ("required_documents",), "required_documents", True),
    RuleDefinition("DOCUMENT_TYPE_MATCH", SCHOLARSHIP_SERVICE_ID, "Document types are correct", "Checks each selected document type.", Severity.ERROR, "document", ("document.document_type",), "document_types", True),
    RuleDefinition("DOCUMENT_READABILITY", SCHOLARSHIP_SERVICE_ID, "Documents can be read", "Checks the processing readability signal.", Severity.ERROR, "document", ("document.readable",), "readability", True),
    RuleDefinition("BANK_ACCOUNT_NAME_MATCH", SCHOLARSHIP_SERVICE_ID, "Bank name is close", "Checks the bank account holder name.", Severity.WARNING, "bank", ("bank_proof.account_holder_name",), "fuzzy_name_match", False),
    RuleDefinition("ELIGIBILITY_INCOME_LIMIT", SCHOLARSHIP_SERVICE_ID, "Income is within the limit", "Checks declared income against the service limit.", Severity.INFO, "eligibility", ("declared_annual_income", "income_limit"), "income_limit", True),
    RuleDefinition("EXTRACTION_CONFIDENCE", SCHOLARSHIP_SERVICE_ID, "Document details are reliable", "Checks confidence for extracted required fields.", Severity.ERROR, "document", ("document.confidence",), "confidence", True),
)
RULES = SCHOLARSHIP_RULES

FARMER_RULES = (
    RuleDefinition("FARMER_ID_PRESENT", FARMER_SERVICE_ID, "Farmer ID is present", "Checks the AgriStack Farmer ID fixture.", Severity.ERROR, "identity", ("farmer_id.farmer_id",), "farmer_id", True),
    RuleDefinition("LAND_NAME_MATCH", FARMER_SERVICE_ID, "Land-record name matches", "Checks the Aadhaar and 7/12 names.", Severity.ERROR, "identity", ("identity.name", "land_record.name"), "land_name_match", True),
    RuleDefinition("LAND_RECORD_FRESHNESS", FARMER_SERVICE_ID, "Land record is recent", "Checks whether the 7/12 extract is within six months of the demo reference date.", Severity.ERROR, "document", ("land_record.issue_date",), "land_record_freshness", True),
    RuleDefinition("REQUIRED_DOCUMENT_PRESENT", FARMER_SERVICE_ID, "Required documents are present", "Checks every mandatory document slot.", Severity.ERROR, "document", ("required_documents",), "required_documents", True),
    RuleDefinition("DOCUMENT_TYPE_MATCH", FARMER_SERVICE_ID, "Document types are correct", "Checks each selected document type.", Severity.ERROR, "document", ("document.document_type",), "document_types", True),
    RuleDefinition("DOCUMENT_READABILITY", FARMER_SERVICE_ID, "Documents can be read", "Checks the processing readability signal.", Severity.ERROR, "document", ("document.readable",), "readability", True),
    RuleDefinition("BANK_ACCOUNT_NAME_MATCH", FARMER_SERVICE_ID, "Bank name is close", "Checks the bank account holder name.", Severity.WARNING, "bank", ("bank_proof.account_holder_name",), "fuzzy_name_match", False),
    RuleDefinition("EXTRACTION_CONFIDENCE", FARMER_SERVICE_ID, "Document details are reliable", "Checks confidence for extracted required fields.", Severity.ERROR, "document", ("document.confidence",), "confidence", True),
)

SERVICES = {
    SCHOLARSHIP_SERVICE_ID: ServiceDefinition(SCHOLARSHIP_SERVICE_ID, "MahaDBT Post-Matric Scholarship PreCheck", "A simulated pre-submission check based on published scholarship requirements.", SCHOLARSHIP_RULES, {"identity": "identity_proof", "income_certificate": "income_certificate", "bank_proof": "bank_statement", "supporting_proof": "caste_certificate"}),
    FARMER_SERVICE_ID: ServiceDefinition(FARMER_SERVICE_ID, "MahaDBT Farm Mechanization Subsidy PreCheck", "A simulated pre-submission check based on published MahaDBT farmer requirements.", FARMER_RULES, {"identity": "aadhaar_card", "farmer_id": "agristack_farmer_id", "land_record": "seven_twelve_extract", "eight_a": "eight_a_extract", "bank_proof": "bank_statement", "equipment_quote": "equipment_quotation", "testing_certificate": "equipment_testing_certificate"}),
}


def get_service(service_id: str = SERVICE_ID) -> ServiceDefinition:
    try:
        return SERVICES[service_id]
    except KeyError as error:
        raise KeyError(f"Unknown service: {service_id}") from error


def list_service_definitions() -> tuple[ServiceDefinition, ...]:
    return tuple(SERVICES.values())
