from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from app.domain.extractor import MockDocumentExtractor
from app.domain.fixtures import SERVICE_ID, seeded_failing_application
from app.domain.services import get_service
from app.domain.models import ApplicationEvidence, ExtractedDocument, ValidationReport
from app.domain.validation import validate_application


@dataclass
class SessionState:
    session_id: UUID
    application_id: UUID
    evidence: ApplicationEvidence
    current_step: str = "eligibility"
    eligibility: dict[str, Any] = field(default_factory=dict)
    processed: bool = False
    latest_report: ValidationReport | None = None
    submitted: bool = False
    events: list[dict[str, Any]] = field(default_factory=list)


class DemoStateStore:
    def __init__(self) -> None:
        self.sessions: dict[UUID, SessionState] = {}
        self.extractor = MockDocumentExtractor()

    def create(self, service_id: str = SERVICE_ID) -> SessionState:
        get_service(service_id)
        session_id = uuid4()
        state = SessionState(session_id=session_id, application_id=uuid4(), evidence=seeded_failing_application(service_id))
        self.sessions[session_id] = state
        self.audit(state, "application_started")
        return state

    def get(self, session_id: UUID) -> SessionState | None:
        return self.sessions.get(session_id)

    def audit(self, state: SessionState, event_type: str, metadata: dict[str, Any] | None = None) -> None:
        state.events.append({
            "event_type": event_type,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "metadata": metadata or {},
        })

    def replace_document(self, state: SessionState, document: ExtractedDocument) -> None:
        documents = dict(state.evidence.documents)
        documents[document.document_key] = document
        state.evidence = ApplicationEvidence(**{**state.evidence.__dict__, "documents": documents})
        state.processed = False
        state.latest_report = None

    def process(self, state: SessionState) -> None:
        documents = {}
        for key, document in state.evidence.documents.items():
            documents[key] = self.extractor.extract(document).document
        state.evidence = ApplicationEvidence(**{**state.evidence.__dict__, "documents": documents})
        state.processed = True
        state.current_step = "readiness"
        self.audit(state, "extraction_performed", {"document_count": len(documents)})

    def validate(self, state: SessionState) -> ValidationReport:
        if not state.processed:
            self.process(state)
        self.audit(state, "validation_started")
        report = validate_application(state.evidence)
        state.latest_report = report
        state.current_step = "ready" if report.readiness.status == "READY_TO_SUBMIT" else "report"
        self.audit(state, "rule_results_generated", {"result_count": len(report.results)})
        return report


store = DemoStateStore()


def reset_store() -> None:
    store.sessions.clear()
