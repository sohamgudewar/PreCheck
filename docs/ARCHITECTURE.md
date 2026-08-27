# PreCheck Architecture

## Decision
Use a modular monolith split into two deployable applications:

- `apps/web`: Next.js and TypeScript mobile-first client.
- `apps/api`: FastAPI and Python domain/API service.
- `packages/contracts`: optional generated or hand-maintained transport schemas only when duplication becomes costly.
- `demo-fixtures`: synthetic documents and seeded applicant data.
- `docs`: supporting deployment and operational notes.

The backend owns business decisions. The frontend renders state and calls documented APIs; it never calculates eligibility or readiness independently.

## Backend modules
- `config`: environment-backed settings, CORS, limits, and feature flags.
- `sessions`: create, resume, reset, and lifecycle state.
- `services`: service catalog and service-specific configuration.
- `applications`: applicant profile, eligibility answers, and application state.
- `documents`: upload validation, fixture selection, extraction orchestration, and document lifecycle.
- `validation`: rule definitions, evaluation context, result explanations, and scoring.
- `submissions`: mocked government submission adapter and timeline events.
- `audit`: append-only workflow events with PII-minimizing payloads.
- `adapters`: interfaces plus mock implementations for identity, document verification, submission, and notification.

## Request flow
1. Web calls the session endpoint.
2. API creates or resumes a session and loads the seeded application.
3. User actions update application state through typed endpoints.
4. Document processing invokes `DocumentExtractor`; default implementation is `MockDocumentExtractor`.
5. Validation loads the service rule set and evaluates it against normalized application and extracted-field data.
6. Readiness scoring aggregates rule outcomes. Submission checks mandatory blockers server-side again.
7. `MockGovernmentSubmissionAdapter` creates deterministic status events.

## Integration boundaries
- `IdentityVerificationAdapter`: mocked identity comparison; no real identity provider.
- `DocumentVerificationAdapter`: mocked type, validity, and readability checks.
- `GovernmentSubmissionAdapter`: mocked submit and status progression.
- `NotificationAdapter`: no-op or in-app timeline implementation.
- `DocumentExtractor`: mock fixture extractor by default; optional provider may be added behind configuration and must not be required.

## Persistence
PostgreSQL is the target database. SQLite may be supported for zero-config local development if SQLAlchemy behavior remains compatible. Alembic migrations are required. Uploaded files are stored outside the database through a local development storage adapter; production storage must be an environment-configured object store or temporary provider. The demo can use fixture references instead of real binary uploads.

## Deployment shape
- Web on a free frontend host such as Vercel.
- API on a free-compatible service such as Render.
- PostgreSQL on a free tier such as Supabase.
- No provider-specific business logic; URLs, CORS origins, database URL, and secrets come from environment variables.

## Architectural risks and simplifications
| Risk | Impact | Decision or mitigation |
|---|---|---|
| Free API hosting may sleep or have cold starts | A live judging demo may appear slow or time out | Show processing states, use bounded retries, run a health check before judging, and keep the demo path deterministic. A paid always-on instance is explicitly out of scope. |
| Free database quotas, expiry policies, or regional limits may change | A public deployment may stop working at zero cost | Keep the schema small, add cleanup/expiry for demo sessions, document provider limits, and retain a local SQLite fallback for development and rehearsal. |
| Ephemeral filesystem on free API hosting | Uploaded binaries may disappear between requests or deploys | The judge path uses server-side fixture keys and structured mock documents. Real binary upload is an edge-case capability, not a dependency for the core demo. |
| Cross-origin web/API deployment | Misconfigured CORS can block the journey | Configure allowed origins through environment variables and test the deployed origin with a health and Start Demo smoke check. |
| Optional AI/OCR adds cost, latency, and nondeterminism | The core demo could fail without a key or network | `MockDocumentExtractor` is the default and complete implementation. Any external extractor is a later adapter behind a disabled-by-default flag. |
| Multiple sources of truth | Frontend and backend could disagree on score or eligibility | The API owns workflow state, rule evaluation, score, and submission gating. The web only renders the API projection. |

Intentional complexity limits:
- Do not create a separate contracts package until generated schemas or a second client justify it.
- Do not persist a general-purpose workflow engine; use an explicit application step/status model for the one demo service.
- Do not implement real object storage, notifications, authentication, or background workers before the critical journey passes.
- Do not require uploaded file bytes in the happy path; structured fixtures make the demo reliable and low-bandwidth.

## Security and resilience
- Validate declared and detected MIME type, extension, and size.
- Sanitize filenames and generate server-side storage keys.
- Never log document bytes or extracted PII values in audit events.
- Use Pydantic request validation, safe error envelopes, restrictive CORS, and a small per-session rate limit where practical.
- Store secrets only in environment variables; commit `.env.example` without values.
- Treat resume, reset, retry, and idempotency as first-class workflow behavior.

## Frontend structure
Use route-level screens for the journey and small presentational components for progress, issue cards, document status, loading, errors, and timeline events. Keep the initial bundle light: native file input, CSS, and existing component primitives; lazy-load non-critical about content and optional visualization.

## State model
The API is authoritative. The web stores only a session identifier and last known route in browser storage, with no document contents. On load it requests session state and routes to the appropriate resumable step. Reset invalidates the demo state and creates a new seeded run.

Phase 3 endpoint behavior uses an in-memory demo repository so the complete backend journey can be exercised without database modeling or a frontend. This is intentionally a temporary implementation boundary: sessions survive requests and refreshes while the API process is running, but not an API restart. Persistent SQLAlchemy repositories and entity migrations belong to the later persistence work and must be completed before production claims.

## Architectural quality gates
- Rule evaluation is unit-testable without HTTP or database setup.
- Adapters are replaceable without changing domain rules.
- API schemas distinguish user-editable corrections from extracted evidence.
- Every state transition emits an audit event.
- A fresh clone can run with documented local dependencies and no paid service or API key.
- A zero-cost deployment remains functional when optional AI, notifications, object storage, and real integrations are unavailable.
