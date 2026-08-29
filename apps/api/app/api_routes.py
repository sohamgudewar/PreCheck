from datetime import datetime, timezone
from pathlib import PurePath
import re
from typing import Any
from uuid import UUID, uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.api_schemas import CorrectionPayload, EligibilityPayload, FixtureSelectionPayload, SubmissionPayload
from app.api_state import SessionState, store
from app.domain.extractor import DocumentExtractionError
from app.domain.models import ExtractedDocument
from app.domain.services import FARMER_SERVICE_ID, SERVICE_ID, get_service, list_service_definitions

router = APIRouter(prefix="/api/v1")
MAX_UPLOAD_BYTES = 5 * 1024 * 1024
ALLOWED_MIME_TYPES = {"application/pdf", "image/jpeg", "image/png"}
FILE_SIGNATURES = {"application/pdf": (b"%PDF-",), "image/jpeg": (b"\xff\xd8\xff",), "image/png": (b"\x89PNG\r\n\x1a\n",)}
FILE_EXTENSIONS = {"application/pdf": {".pdf"}, "image/jpeg": {".jpg", ".jpeg"}, "image/png": {".png"}}
FIXTURES: dict[str, dict[str, Any]] = {
    "identity_mismatch": {"document_key": "identity", "document_type": "identity_proof", "fields": {"name": "Rahul S Patil", "date_of_birth": "2002-06-14"}},
    "identity_corrected": {"document_key": "identity", "document_type": "identity_proof", "fields": {"name": "Rahul Patil", "date_of_birth": "2002-06-14"}},
    "income_expired_mismatch": {"document_key": "income_certificate", "document_type": "income_certificate", "fields": {"name": "Rahul Sunil Patil", "annual_income": 180000, "expiry_date": "2025-06-13"}},
    "income_current_corrected": {"document_key": "income_certificate", "document_type": "income_certificate", "fields": {"name": "Rahul Patil", "annual_income": 180000, "expiry_date": "2027-06-13"}},
    "bank_name_close": {"document_key": "bank_proof", "document_type": "bank_statement", "fields": {"account_holder_name": "Rahul S. Patil"}},
    "bank_corrected": {"document_key": "bank_proof", "document_type": "bank_statement", "fields": {"account_holder_name": "Rahul Patil"}},
    "supporting_document_valid": {"document_key": "supporting_proof", "document_type": "caste_certificate", "fields": {"category": "Scheduled Caste", "issuing_state": "Maharashtra"}},
    "wrong_type": {"document_key": "supporting_proof", "document_type": "bank_statement", "fields": {"address": "Pune"}},
    "low_confidence": {"document_key": "identity", "document_type": "identity_proof", "confidence": 0.4, "fields": {"name": "Rahul Patil", "date_of_birth": "2002-06-14"}},
    "unreadable": {"document_key": "identity", "document_type": "identity_proof", "readable": False, "fields": {"name": "Rahul Patil", "date_of_birth": "2002-06-14"}},
    "extraction_failure": {"document_key": "identity", "document_type": "identity_proof", "processing_status": "extraction_failed", "fields": {}},
    "farmer_land_record_current": {"document_key": "land_record", "document_type": "seven_twelve_extract", "fields": {"name": "Sunita Jadhav", "issue_date": "2026-07-15", "district": "Nashik"}},
    "farmer_bank_corrected": {"document_key": "bank_proof", "document_type": "bank_statement", "fields": {"account_holder_name": "Sunita Jadhav", "aadhaar_linked": True}},
    "farmer_testing_certificate": {"document_key": "testing_certificate", "document_type": "equipment_testing_certificate", "fields": {"agency": "Demo approved testing agency", "equipment": "Power tiller"}},
}


def fail(code: str, message: str, http_status: int = 400, details: dict[str, Any] | None = None) -> None:
    raise HTTPException(status_code=http_status, detail={"code": code, "message": message, "details": details})


def get_state(session_id: UUID) -> SessionState:
    state = store.get(session_id)
    if state is None:
        fail("SESSION_NOT_FOUND", "This demo session was not found.", status.HTTP_404_NOT_FOUND)
    return state


def session_projection(state: SessionState) -> dict[str, Any]:
    service = get_service(state.evidence.service_id)
    return {
        "session_id": state.session_id,
        "application_id": state.application_id,
        "service_id": service.service_id,
        "service_name": service.name,
        "applicant": {"name": state.evidence.applicant_name, "date_of_birth": state.evidence.applicant_date_of_birth.isoformat(), "state": "Maharashtra"},
        "current_step": state.current_step,
        "eligibility": state.eligibility,
        "submitted": state.submitted,
    }


def document_projection(state: SessionState) -> dict[str, Any]:
    expected_types = get_service(state.evidence.service_id).expected_document_types
    documents = []
    for key in state.evidence.required_documents:
        document = state.evidence.documents.get(key)
        documents.append({"document_key": key, "required": True, "status": "processed" if document and state.processed else "selected" if document else "missing", "expected_type": expected_types[key], "document_type": document.document_type if document else None})
    return {"application_id": state.application_id, "documents": documents}


def report_projection(report: Any) -> dict[str, Any]:
    return {"results": [result.__dict__ for result in report.results], "readiness": report.readiness.__dict__}


@router.post("/demo/sessions")
def create_session(service_id: str = SERVICE_ID) -> dict[str, Any]:
    try:
        return session_projection(store.create(service_id))
    except KeyError:
        fail("SERVICE_NOT_FOUND", "That demo service is not available.", status.HTTP_404_NOT_FOUND)


@router.get("/demo/sessions/{session_id}")
def resume_session(session_id: UUID) -> dict[str, Any]:
    return session_projection(get_state(session_id))


@router.delete("/demo/sessions/{session_id}")
def delete_session(session_id: UUID) -> dict[str, str]:
    get_state(session_id)
    del store.sessions[session_id]
    return {"status": "reset", "message": "Demo session reset."}


@router.get("/services")
def list_services() -> dict[str, list[dict[str, str]]]:
    return {"services": [{"service_id": service.service_id, "name": service.name, "description": service.description} for service in list_service_definitions()]}


@router.get("/services/{service_id}")
def service_details(service_id: str) -> dict[str, Any]:
    try:
        service = get_service(service_id)
    except KeyError:
        fail("SERVICE_NOT_FOUND", "That service is not available.", status.HTTP_404_NOT_FOUND)
    return {"service_id": service.service_id, "name": service.name, "description": service.description, "questions": ["state", "annual_income", "category_eligible", "confirms_basic_eligibility"], "required_documents": list(service.expected_document_types)}


@router.put("/applications/{application_id}/eligibility")
def save_eligibility(application_id: UUID, payload: EligibilityPayload) -> dict[str, Any]:
    state = next((item for item in store.sessions.values() if item.application_id == application_id), None)
    if state is None:
        fail("APPLICATION_NOT_FOUND", "This application was not found.", status.HTTP_404_NOT_FOUND)
    if not payload.confirms_basic_eligibility or not payload.category_eligible:
        fail("INVALID_ANSWER", "Please confirm the basic eligibility questions.", status.HTTP_422_UNPROCESSABLE_ENTITY)
    state.eligibility = payload.model_dump()
    state.current_step = "checklist"
    store.audit(state, "eligibility_completed")
    return {"application_id": application_id, "current_step": state.current_step, "eligibility": state.eligibility, "documents": document_projection(state)["documents"]}


@router.get("/applications/{application_id}/documents")
def list_documents(application_id: UUID) -> dict[str, Any]:
    state = next((item for item in store.sessions.values() if item.application_id == application_id), None)
    if state is None:
        fail("APPLICATION_NOT_FOUND", "This application was not found.", status.HTTP_404_NOT_FOUND)
    return document_projection(state)


@router.post("/applications/{application_id}/documents/select-fixture")
def select_fixture(application_id: UUID, payload: FixtureSelectionPayload) -> dict[str, Any]:
    state = next((item for item in store.sessions.values() if item.application_id == application_id), None)
    if state is None:
        fail("APPLICATION_NOT_FOUND", "This application was not found.", status.HTTP_404_NOT_FOUND)
    fixture = FIXTURES.get(payload.fixture_key)
    if fixture is None or fixture["document_key"] != payload.document_key:
        fail("WRONG_DOCUMENT_TYPE", "That synthetic document does not belong in this document slot.", status.HTTP_422_UNPROCESSABLE_ENTITY)
    fields = dict(fixture["fields"])
    if "date_of_birth" in fields:
        fields["date_of_birth"] = datetime.fromisoformat(fields["date_of_birth"]).date()
    for date_key in ("expiry_date", "issue_date"):
        if date_key in fields:
            fields[date_key] = datetime.fromisoformat(fields[date_key]).date()
    document = ExtractedDocument(payload.document_key, fixture["document_type"], fields, confidence=fixture.get("confidence", 1.0), readable=fixture.get("readable", True), processing_status=fixture.get("processing_status", "processed"))
    store.replace_document(state, document)
    store.audit(state, "document_uploaded", {"document_key": payload.document_key, "source": "synthetic_fixture"})
    return {"application_id": application_id, "document": {"document_key": payload.document_key, "fixture_key": payload.fixture_key, "status": "selected", "display_name": "Synthetic demo document"}}


@router.post("/applications/{application_id}/documents/upload")
async def upload_document(application_id: UUID, document_key: str = Form(...), file: UploadFile = File(...)) -> dict[str, Any]:
    state = next((item for item in store.sessions.values() if item.application_id == application_id), None)
    if state is None:
        fail("APPLICATION_NOT_FOUND", "This application was not found.", status.HTTP_404_NOT_FOUND)
    expected_types = get_service(state.evidence.service_id).expected_document_types
    if document_key not in expected_types:
        fail("WRONG_DOCUMENT_TYPE", "Choose a document slot from the checklist.", status.HTTP_422_UNPROCESSABLE_ENTITY)
    if file.content_type not in ALLOWED_MIME_TYPES:
        fail("UNSUPPORTED_FILE_TYPE", "Choose a PDF, JPG, or PNG document.", status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)
    filename = PurePath(file.filename or "document").name
    extension = PurePath(filename).suffix.lower()
    if extension not in FILE_EXTENSIONS[file.content_type]:
        fail("UNSUPPORTED_FILE_TYPE", "The file extension does not match its type.", status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)
    contents = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(contents) > MAX_UPLOAD_BYTES:
        fail("FILE_TOO_LARGE", "This file is larger than the 5 MB limit.", status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)
    if not any(contents.startswith(signature) for signature in FILE_SIGNATURES[file.content_type]):
        fail("UNSUPPORTED_FILE_TYPE", "The file contents do not match its declared type.", status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", filename)[:120] or "document"
    document = ExtractedDocument(document_key, expected_types[document_key], {"filename": safe_name}, processing_status="uploaded")
    store.replace_document(state, document)
    store.audit(state, "document_uploaded", {"document_key": document_key, "source": "upload", "size_bytes": len(contents)})
    return {"application_id": application_id, "document_id": str(uuid4()), "document_key": document_key, "status": "uploaded"}


@router.post("/applications/{application_id}/documents/process")
def process_documents(application_id: UUID) -> dict[str, Any]:
    state = next((item for item in store.sessions.values() if item.application_id == application_id), None)
    if state is None:
        fail("APPLICATION_NOT_FOUND", "This application was not found.", status.HTTP_404_NOT_FOUND)
    if not state.evidence.documents:
        fail("MISSING_DOCUMENT", "Select at least one document before processing.", status.HTTP_422_UNPROCESSABLE_ENTITY)
    try:
        store.process(state)
    except DocumentExtractionError:
        fail("EXTRACTION_FAILED", "We could not read this document. Try a clearer document.", status.HTTP_422_UNPROCESSABLE_ENTITY)
    return {"application_id": application_id, "status": "processed", "documents": document_projection(state)["documents"]}


@router.post("/applications/{application_id}/validation-runs")
def run_validation(application_id: UUID) -> dict[str, Any]:
    state = next((item for item in store.sessions.values() if item.application_id == application_id), None)
    if state is None:
        fail("APPLICATION_NOT_FOUND", "This application was not found.", status.HTTP_404_NOT_FOUND)
    try:
        report = store.validate(state)
    except Exception:
        fail("VALIDATION_FAILED", "The check could not be completed. Your previous report is still available.", status.HTTP_503_SERVICE_UNAVAILABLE)
    return {"application_id": application_id, "status": "completed", **report_projection(report)}


@router.get("/applications/{application_id}/validation-runs/latest")
def latest_validation(application_id: UUID) -> dict[str, Any]:
    state = next((item for item in store.sessions.values() if item.application_id == application_id), None)
    if state is None:
        fail("APPLICATION_NOT_FOUND", "This application was not found.", status.HTTP_404_NOT_FOUND)
    if state.latest_report is None:
        fail("VALIDATION_NOT_FOUND", "Run a check before opening the readiness report.", status.HTTP_404_NOT_FOUND)
    return {"application_id": application_id, **report_projection(state.latest_report)}


@router.post("/applications/{application_id}/corrections")
def correct_application(application_id: UUID, payload: CorrectionPayload) -> dict[str, Any]:
    state = next((item for item in store.sessions.values() if item.application_id == application_id), None)
    if state is None:
        fail("APPLICATION_NOT_FOUND", "This application was not found.", status.HTTP_404_NOT_FOUND)
    if payload.operation != "replace_fixture" or not payload.document_key or not payload.fixture_key:
        fail("INVALID_CORRECTION", "Choose a document replacement to continue.", status.HTTP_422_UNPROCESSABLE_ENTITY)
    select_fixture(application_id, FixtureSelectionPayload(document_key=payload.document_key, fixture_key=payload.fixture_key))
    state.current_step = "documents"
    store.audit(state, "application_corrected", {"document_key": payload.document_key})
    return {"session_id": state.session_id, "application_id": state.application_id, "current_step": state.current_step, "message": "Correction saved. Process the document and run the check again."}


@router.post("/applications/{application_id}/submit")
def submit_application(application_id: UUID, payload: SubmissionPayload | None = None) -> dict[str, Any]:
    state = next((item for item in store.sessions.values() if item.application_id == application_id), None)
    if state is None:
        fail("APPLICATION_NOT_FOUND", "This application was not found.", status.HTTP_404_NOT_FOUND)
    if payload and payload.simulate_failure:
        fail("SUBMISSION_FAILED", "The simulated processing system is unavailable. No submission was completed.", status.HTTP_503_SERVICE_UNAVAILABLE)
    try:
        report = state.latest_report or store.validate(state)
    except Exception:
        fail("VALIDATION_FAILED", "The check could not be completed. Please try again.", status.HTTP_503_SERVICE_UNAVAILABLE)
    if report.readiness.status != "READY_TO_SUBMIT":
        fail("SUBMISSION_BLOCKED", "Fix the blocking issues before submitting.", status.HTTP_409_CONFLICT, {"readiness": report.readiness.__dict__})
    state.submitted = True
    state.current_step = "timeline"
    store.audit(state, "simulated_submission_completed")
    return {"application_id": application_id, "status": "SUBMITTED", "simulated": True, "reference": f"DEMO-{str(application_id)[:8].upper()}"}


@router.get("/applications/{application_id}/timeline")
def timeline(application_id: UUID) -> dict[str, Any]:
    state = next((item for item in store.sessions.values() if item.application_id == application_id), None)
    if state is None:
        fail("APPLICATION_NOT_FOUND", "This application was not found.", status.HTTP_404_NOT_FOUND)
    if not state.submitted:
        fail("SUBMISSION_NOT_FOUND", "Submit the application to view its simulated timeline.", status.HTTP_404_NOT_FOUND)
    messages = [("PREPARED", "Application prepared"), ("PRECHECK_COMPLETE", "PreCheck verification completed"), ("SUBMITTED", "Application submitted to simulated service"), ("RECEIVED", "Application received"), ("CHECKS_COMPLETE", "Initial checks completed"), ("DEMO_COMPLETE", "Demo processing complete")]
    return {"application_id": application_id, "simulated": True, "events": [{"sequence": index, "status": status_name, "message": message, "occurred_at": datetime.now(timezone.utc).isoformat()} for index, (status_name, message) in enumerate(messages, start=1)]}
