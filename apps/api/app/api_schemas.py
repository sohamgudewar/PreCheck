from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class EligibilityPayload(BaseModel):
    state: str = Field(min_length=2, max_length=64)
    annual_income: int = Field(ge=0, le=10_000_000)
    category_eligible: bool = True
    confirms_basic_eligibility: bool


class FixtureSelectionPayload(BaseModel):
    document_key: str = Field(min_length=1, max_length=64)
    fixture_key: str = Field(min_length=1, max_length=64)


class CorrectionPayload(BaseModel):
    operation: str
    document_key: str | None = None
    fixture_key: str | None = None
    applicant_name: str | None = Field(default=None, min_length=2, max_length=120)


class SubmissionPayload(BaseModel):
    simulate_failure: bool = False


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: dict[str, Any] | None = None


class SessionResponse(BaseModel):
    session_id: UUID
    application_id: UUID
    service_id: str
    service_name: str
    applicant: dict[str, str]
    current_step: str
    eligibility: dict[str, Any]
    submitted: bool


class FixtureResponse(BaseModel):
    document_key: str
    fixture_key: str
    status: str
    display_name: str


class CorrectionResponse(BaseModel):
    session_id: UUID
    application_id: UUID
    current_step: str
    message: str
