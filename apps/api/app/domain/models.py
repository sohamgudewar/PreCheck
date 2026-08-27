from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum
from typing import Any


class Outcome(StrEnum):
    PASS = "PASS"
    WARNING = "WARNING"
    FAIL = "FAIL"


class Severity(StrEnum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


@dataclass(frozen=True)
class RuleDefinition:
    rule_id: str
    service_id: str
    title: str
    description: str
    severity: Severity
    category: str
    required_fields: tuple[str, ...]
    evaluation_type: str
    blocking: bool


@dataclass(frozen=True)
class ExtractedDocument:
    document_key: str
    document_type: str
    fields: dict[str, Any] = field(default_factory=dict)
    confidence: float = 1.0
    readable: bool = True
    processing_status: str = "processed"


@dataclass(frozen=True)
class ApplicationEvidence:
    service_id: str
    applicant_name: str
    applicant_date_of_birth: date
    declared_annual_income: int
    income_limit: int
    documents: dict[str, ExtractedDocument]
    required_documents: tuple[str, ...]
    reference_date: date


@dataclass(frozen=True)
class ValidationResult:
    rule_id: str
    title: str
    outcome: Outcome
    checked: str
    evidence: str
    why_it_matters: str
    remediation: str
    blocks_submission: bool
    confidence: float | None = None


@dataclass(frozen=True)
class ReadinessAssessment:
    score: int
    status: str
    blocking_count: int
    warning_count: int
    passed_count: int


@dataclass(frozen=True)
class ValidationReport:
    results: tuple[ValidationResult, ...]
    readiness: ReadinessAssessment
