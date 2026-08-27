# PreCheck Failure Matrix

| Failure | Detection point | User-facing response | Recovery | Test |
|---|---|---|---|---|
| Unsupported file type | Upload | Explain accepted types | Choose PDF/JPEG/PNG fixture or file | API + E2E |
| File too large | Upload | Show size limit | Choose smaller file | API |
| Missing document | Checklist/validation | Name the missing document and purpose | Select or upload replacement | Unit + E2E |
| Wrong document type | Processing/validation | Explain expected versus selected type | Replace fixture | Unit + API |
| Expired certificate | Validation | Explain certificate is no longer valid | Select current certificate | Unit + E2E |
| Name mismatch | Validation | Show safe display values and correction action | Correct application or replace document | Unit + E2E |
| DOB mismatch | Validation | Explain dates do not match | Correct typed answer or replace document | Unit + API |
| Bank-name mismatch | Validation | Mark warning and explain review risk | Correct bank fixture/details | Unit + E2E |
| Failed extraction | Processing | Ask user to try another clear document | Retry or replace fixture | API + E2E |
| Low-confidence extraction | Processing/validation | Explain a field could not be read reliably | Replace with clearer fixture | Unit + API |
| Server/network error | Any request | Preserve local route and offer retry | Retry idempotent request | Playwright mocked network |
| Validation failure | Validation endpoint | Show safe error and retain previous report | Retry after service recovery | API |
| Submission failure | Submit endpoint | State that no simulated submission completed | Retry without duplicating submission | API + E2E |
| Refresh mid-flow | Browser refresh | Resume server-authoritative step | Continue from last state | Playwright |
| Resume unfinished demo | New browser/session load | Load existing demo or offer restart | Resume/reset | Playwright |

## Execution status
All rows above have an automated check in the current prototype. API-focused rows are covered by `apps/api/tests/test_api.py`, `apps/api/tests/test_validation.py`, and `apps/api/tests/test_validation_edge_cases.py`. Browser-focused rows were exercised against the live FastAPI and Next.js servers at a 360px viewport, including network retry, report refresh/resume, timeline refresh/resume, correction, submission, and restart.

## Error handling principles
- No raw stack traces, file paths, or provider errors are shown to users.
- A failed operation must not erase the last valid state.
- Retry buttons are disabled while a request is in flight.
- Upload failure does not create a usable document record.
- Submit failure is idempotent and does not fabricate a timeline.
- Validation errors preserve the prior immutable report and identify whether a retry is safe.
- All error messages use simple language and explain the next action.

## Security checks
Reject mismatched MIME declarations, dangerous filenames, oversized payloads, and unallowlisted fixture keys. Keep logs to event type, identifiers, counts, and statuses; do not log contents or raw extracted PII.
