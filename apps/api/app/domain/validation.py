from collections.abc import Callable
from datetime import date, timedelta
import re

from app.domain.models import (
    ApplicationEvidence,
    ExtractedDocument,
    Outcome,
    ReadinessAssessment,
    RuleDefinition,
    ValidationReport,
    ValidationResult,
)
from app.domain.services import get_service

Evaluator = Callable[[RuleDefinition, ApplicationEvidence], ValidationResult]


def _normalize_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def _name_tokens(value: str) -> list[str]:
    return re.findall(r"[a-z]+", value.lower())


def _document(evidence: ApplicationEvidence, key: str) -> ExtractedDocument | None:
    return evidence.documents.get(key)


def _result(rule: RuleDefinition, outcome: Outcome, checked: str, evidence: str, why: str, fix: str, confidence: float | None = None) -> ValidationResult:
    return ValidationResult(rule.rule_id, rule.title, outcome, checked, evidence, why, fix, rule.blocking and outcome == Outcome.FAIL, confidence)


def _dob_match(rule: RuleDefinition, evidence: ApplicationEvidence) -> ValidationResult:
    document = _document(evidence, "identity")
    actual = document.fields.get("date_of_birth") if document else None
    matches = actual == evidence.applicant_date_of_birth
    return _result(rule, Outcome.PASS if matches else Outcome.FAIL, "Application DOB against identity document DOB", f"Application: {evidence.applicant_date_of_birth.isoformat()}; identity: {actual}", "A date mismatch can stop identity checks.", "Correct the date or replace the identity document.")


def _name_match(rule: RuleDefinition, evidence: ApplicationEvidence) -> ValidationResult:
    identity = _document(evidence, "identity")
    income = _document(evidence, "income_certificate")
    identity_name = identity.fields.get("name") if identity else None
    income_name = income.fields.get("name") if income else None
    matches = bool(identity_name and income_name and _normalize_name(str(identity_name)) == _normalize_name(str(income_name)))
    return _result(rule, Outcome.PASS if matches else Outcome.FAIL, "Identity and income certificate names", f"Identity: {identity_name or 'missing'}; income certificate: {income_name or 'missing'}", "Different names can make the documents look like they belong to different people.", "Use documents with the same name or correct the application name.")


def _certificate_validity(rule: RuleDefinition, evidence: ApplicationEvidence) -> ValidationResult:
    document = _document(evidence, "income_certificate")
    expiry = document.fields.get("expiry_date") if document else None
    valid = isinstance(expiry, date) and expiry >= evidence.reference_date
    return _result(rule, Outcome.PASS if valid else Outcome.FAIL, "Income certificate expiry date against the demo reference date", f"Expiry: {expiry or 'missing'}; reference date: {evidence.reference_date.isoformat()}", "An expired certificate may be rejected during processing.", "Replace it with a current income certificate.")


def _required_documents(rule: RuleDefinition, evidence: ApplicationEvidence) -> ValidationResult:
    missing = [key for key in evidence.required_documents if key not in evidence.documents]
    return _result(rule, Outcome.PASS if not missing else Outcome.FAIL, "Every mandatory document slot", f"Missing: {', '.join(missing) if missing else 'none'}", "A missing mandatory document can stop the application.", "Add the missing supporting document before re-checking.")


def _document_types(rule: RuleDefinition, evidence: ApplicationEvidence) -> ValidationResult:
    expected = get_service(evidence.service_id).expected_document_types
    wrong = [f"{key}: {document.document_type} (expected {expected[key]})" for key, document in evidence.documents.items() if key in expected and document.document_type != expected[key]]
    return _result(rule, Outcome.PASS if not wrong else Outcome.FAIL, "Selected document type against the required slot", "; ".join(wrong) if wrong else "All selected types match", "The wrong document type cannot prove the required detail.", "Replace it with the document type named in the checklist.")


def _readability(rule: RuleDefinition, evidence: ApplicationEvidence) -> ValidationResult:
    unreadable = [key for key, document in evidence.documents.items() if not document.readable or document.processing_status != "processed"]
    return _result(rule, Outcome.PASS if not unreadable else Outcome.FAIL, "Processing and readability status for each document", f"Unreadable or unprocessed: {', '.join(unreadable) if unreadable else 'none'}", "Unreadable documents cannot be checked reliably.", "Choose a clearer document and process it again.")


def _bank_name(rule: RuleDefinition, evidence: ApplicationEvidence) -> ValidationResult:
    document = _document(evidence, "bank_proof")
    actual = str(document.fields.get("account_holder_name", "")) if document else ""
    exact = _normalize_name(actual) == _normalize_name(evidence.applicant_name)
    applicant_tokens = _name_tokens(evidence.applicant_name)
    bank_tokens = _name_tokens(actual)
    close = (
        len(applicant_tokens) >= 2
        and len(bank_tokens) >= 2
        and applicant_tokens[0] == bank_tokens[0]
        and applicant_tokens[-1] == bank_tokens[-1]
    )
    outcome = Outcome.PASS if exact else Outcome.WARNING if close else Outcome.FAIL
    return _result(rule, outcome, "Application name against bank account holder name", f"Application: {evidence.applicant_name}; bank: {actual or 'missing'}", "A name difference may lead to a manual bank review.", "Use bank proof with the application name or confirm the correction.")


def _income_limit(rule: RuleDefinition, evidence: ApplicationEvidence) -> ValidationResult:
    passes = evidence.declared_annual_income <= evidence.income_limit
    return _result(rule, Outcome.PASS if passes else Outcome.FAIL, "Declared annual income against the configured limit", f"Declared: {evidence.declared_annual_income}; limit: {evidence.income_limit}", "Income above the limit may make this service unavailable.", "Check the income answer and choose a service that fits your eligibility.")


def _confidence(rule: RuleDefinition, evidence: ApplicationEvidence) -> ValidationResult:
    low = [key for key, document in evidence.documents.items() if document.confidence < 0.80]
    minimum = min((document.confidence for document in evidence.documents.values()), default=0.0)
    return _result(rule, Outcome.PASS if not low else Outcome.FAIL, "Extraction confidence for selected documents", f"Low confidence: {', '.join(low) if low else 'none'}; minimum: {minimum:.2f}", "Uncertain extracted details can cause a wrong check.", "Replace the document with a clearer synthetic document and process it again.", minimum)


def _farmer_id(rule: RuleDefinition, evidence: ApplicationEvidence) -> ValidationResult:
    document = _document(evidence, "farmer_id")
    farmer_id = document.fields.get("farmer_id") if document else None
    linked = document.fields.get("land_linked") if document else False
    passes = bool(farmer_id and linked)
    return _result(rule, Outcome.PASS if passes else Outcome.FAIL, "AgriStack Farmer ID and land-link status", f"Farmer ID: {farmer_id or 'missing'}; land linked: {bool(linked)}", "A Farmer ID linked to the farmer's land is mandatory for the simulated scheme journey.", "Create or update the Farmer ID at an authorized service centre before applying.")


def _land_name_match(rule: RuleDefinition, evidence: ApplicationEvidence) -> ValidationResult:
    identity = _document(evidence, "identity")
    land = _document(evidence, "land_record")
    identity_name = identity.fields.get("name") if identity else None
    land_name = land.fields.get("name") if land else None
    matches = bool(identity_name and land_name and _normalize_name(str(identity_name)) == _normalize_name(str(land_name)))
    return _result(rule, Outcome.PASS if matches else Outcome.FAIL, "Aadhaar name against the 7/12 extract", f"Aadhaar: {identity_name or 'missing'}; 7/12: {land_name or 'missing'}", "A name difference can prevent the land record from being associated with the applicant.", "Use a current 7/12 extract with the same name as the application.")


def _land_record_freshness(rule: RuleDefinition, evidence: ApplicationEvidence) -> ValidationResult:
    document = _document(evidence, "land_record")
    issued = document.fields.get("issue_date") if document else None
    earliest = evidence.reference_date - timedelta(days=183)
    fresh = isinstance(issued, date) and earliest <= issued <= evidence.reference_date
    return _result(rule, Outcome.PASS if fresh else Outcome.FAIL, "7/12 issue date against the six-month freshness window", f"Issued: {issued or 'missing'}; accepted from: {earliest.isoformat()}", "MahaDBT guidance asks for a latest land extract issued within six months.", "Replace it with a 7/12 extract issued within the last six months.")


EVALUATORS: dict[str, Evaluator] = {
    "date_match": _dob_match,
    "cross_document_name_match": _name_match,
    "expiry_date": _certificate_validity,
    "required_documents": _required_documents,
    "document_types": _document_types,
    "readability": _readability,
    "fuzzy_name_match": _bank_name,
    "income_limit": _income_limit,
    "confidence": _confidence,
    "farmer_id": _farmer_id,
    "land_name_match": _land_name_match,
    "land_record_freshness": _land_record_freshness,
}


def readiness_score(results: tuple[ValidationResult, ...] | list[ValidationResult]) -> ReadinessAssessment:
    blocking_failures = sum(result.outcome == Outcome.FAIL and result.blocks_submission for result in results)
    warnings = sum(result.outcome == Outcome.WARNING for result in results)
    passed = sum(result.outcome == Outcome.PASS for result in results)
    score = max(0, min(100, 100 - (blocking_failures * 12) - (warnings * 6)))
    return ReadinessAssessment(score, "READY_TO_SUBMIT" if blocking_failures == 0 else "NOT_READY", blocking_failures, warnings, passed)


def validate_application(evidence: ApplicationEvidence) -> ValidationReport:
    service = get_service(evidence.service_id)
    results = tuple(EVALUATORS[rule.evaluation_type](rule, evidence) for rule in service.rules)
    ordered = tuple(sorted(results, key=lambda result: (0 if result.outcome == Outcome.FAIL else 1 if result.outcome == Outcome.WARNING else 2, result.rule_id)))
    return ValidationReport(ordered, readiness_score(ordered))
