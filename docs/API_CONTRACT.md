# PreCheck API Contract

## Conventions
Base path: `/api/v1`. JSON uses `snake_case`. Errors use a stable envelope with `code`, `message`, and optional field-level `details`; messages are safe for public display. Session identifiers are opaque UUIDs. Mutations should be idempotent where retry is expected.

## Health
`GET /health` returns service health and version without secrets.

## Demo and services
`POST /demo/sessions` creates or loads the seeded session and returns session, application, current step, service summary, applicant display data, and initial workflow state.

`GET /demo/sessions/{session_id}` resumes the complete non-secret session projection.

`DELETE /demo/sessions/{session_id}` resets/deletes the demo session and returns confirmation.

`GET /services` lists active services. `GET /services/{service_id}` returns questions, document requirements, and copy metadata.

## Eligibility
`PUT /applications/{application_id}/eligibility` accepts the typed eligibility answers and returns the updated checklist state. Invalid or incomplete answers return `422`.

## Documents
`GET /applications/{application_id}/documents` returns required slots and current statuses.

`POST /applications/{application_id}/documents/select-fixture` selects a named synthetic fixture for a required slot. Fixture names are server-allowlisted.

`POST /applications/{application_id}/documents/upload` accepts a multipart upload subject to MIME, extension, size, and filename validation. It returns a document id and processing status; raw contents are never echoed.

`POST /applications/{application_id}/documents/process` processes selected documents through the configured extractor. The response includes field labels, normalized display-safe values, confidence, and processing outcomes, but not raw file bytes.

## Validation and correction
`POST /applications/{application_id}/validation-runs` runs the active deterministic rule set. It returns run status, results, readiness assessment, grouped counts, and next action.

`GET /applications/{application_id}/validation-runs/latest` returns the latest report.

`POST /applications/{application_id}/corrections` accepts a typed correction operation, such as replacing a fixture, editing an allowed application field, or acknowledging a non-blocking warning. It returns updated application state and requires a new validation run before submission.

Every result contains: `rule_id`, `title`, `outcome`, `checked`, `evidence`, `why_it_matters`, `remediation`, and `blocks_submission`.

## Submission and timeline
`POST /applications/{application_id}/submit` re-checks mandatory blockers server-side, then calls the mock submission adapter. It returns a simulated submission reference and initial status. Blocked applications return a business error with the current report.

`GET /applications/{application_id}/timeline` returns ordered simulated events with display time, status, and message.

## Error codes
Stable codes include `SESSION_NOT_FOUND`, `INVALID_STEP`, `INVALID_ANSWER`, `UNSUPPORTED_FILE_TYPE`, `FILE_TOO_LARGE`, `MISSING_DOCUMENT`, `WRONG_DOCUMENT_TYPE`, `EXTRACTION_FAILED`, `LOW_CONFIDENCE_EXTRACTION`, `VALIDATION_FAILED`, `SUBMISSION_BLOCKED`, `SUBMISSION_FAILED`, `RATE_LIMITED`, and `SERVICE_UNAVAILABLE`.

## Transport and operational rules
- CORS allows only configured web origins.
- API does not accept real government identifiers as a prerequisite.
- Processing and validation responses are deterministic for seeded fixtures.
- Network failure can be retried safely for process, validate, and submit requests using idempotency keys.
- API tests cover success and each contract error used in the demo.
