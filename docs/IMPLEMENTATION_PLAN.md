# PreCheck Implementation Plan

## Phase 1: Foundation
- Create monorepo folders and local development configuration.
- Establish Next.js web and FastAPI API applications.
- Add typed settings, CORS, health endpoint, database session, SQLAlchemy models, and Alembic migrations.
- Add `.env.example`, formatting, linting, pytest, and Playwright scaffolding.
- Acceptance: web and API start locally; health check passes; migration and seed commands work.

## Phase 2: Domain layer
- Implement service catalog and isolated MahaDBT Post-Matric Scholarship PreCheck definition.
- Implement session, application, applicant, eligibility, document, extraction, validation, scoring, and submission domain services.
- Add deterministic synthetic fixture catalog and `MockDocumentExtractor`.
- Implement adapter interfaces and mock adapters.
- Acceptance: domain tests cover seeded failure and corrected states without HTTP.

## Phase 3: Backend APIs
- Add demo session create/resume/reset.
- Add service and eligibility endpoints.
- Add fixture selection, secure upload validation, processing, latest report, corrections, submit, and timeline endpoints.
- Add audit events and safe error envelopes.
- Acceptance: API tests cover happy path, blocker path, correction path, and required failure matrix.

## Phase 4: Mobile frontend
- Build landing, service, eligibility, checklist, document, processing, report, issue detail, correction, ready, submission, timeline, and about screens.
- Add a single prominent action per step, progress indicator, accessible form labels, visible focus, loading skeletons, retry states, and 360px layout.
- Keep session id and route only in browser storage.
- Acceptance: primary journey is usable with keyboard and touch-sized controls.

## Phase 5: Demo reliability
- Wire the exact Rahul Patil seeded scenario.
- Verify initial approximate 58% report and intentional issue grouping.
- Add guided replacement/correction actions and deterministic 100% report.
- Add reset and resume flows.
- Acceptance: judge path passes repeatedly from a clean browser context.

## Phase 6: Edge cases
- Complete unsupported type, oversize, missing, wrong type, expired, mismatch, extraction, confidence, network, validation, and submission failures.
- Ensure safe recovery and no state loss.
- Acceptance: every row in the failure matrix has an automated or documented manual check.

## Phase 7: Testing
- Add focused rule and scoring unit tests.
- Add API tests for all journey mutations and contract errors.
- Add critical Playwright test: Start Demo -> failing report -> corrections -> re-check -> ready -> submit -> timeline.
- Add refresh/resume and 360px viewport coverage.
- Acceptance: critical tests pass in CI with no paid services.

## Phase 8: Polish
- Audit contrast, focus order, labels, target sizes, plain-language copy, and error recovery.
- Optimize assets and defer non-critical modules.
- Add visible mock/integration disclaimers and low-bandwidth progress feedback.
- Acceptance: no major placeholder state; all demo controls work.

## Phase 9: Deployment
- Add production Dockerfiles where useful and deployment notes for Vercel, Render-compatible API hosting, and Supabase/Postgres.
- Configure environment variables, migrations, seed policy, health checks, and CORS without provider assumptions.
- Verify free-tier sleep/cold-start behavior, database quota assumptions, ephemeral filesystem behavior, and CORS from the deployed web origin.
- Acceptance: clean deployment starts the demo and does not require an API key; a local rehearsal path remains available if a provider quota or free-tier policy changes.

## Phase 10: Documentation
- Finalize README, architecture, limitations, demo instructions, schema, API contract, rules, failure matrix, and Codex build log.
- Record meaningful Codex-assisted work, tests, refactors, and decisions.
- Acceptance: a new contributor can run and demonstrate the prototype from the docs.

## Change control
Prioritize a reliable vertical slice over extra services. Do not introduce real government integrations, authentication requirements, paid AI, or unrelated infrastructure before the critical journey is passing.

## Zero-budget guardrails
- Core journey must use synthetic fixture selection and `MockDocumentExtractor`; paid OCR, paid AI, and paid storage are never mandatory.
- Keep free-tier hosting optional rather than embedding provider SDKs or assumptions in domain code.
- Prefer small JSON responses and compressed fixtures; do not ship large document bundles or analytics libraries.
- Use expiry and reset for demo sessions so free database storage does not grow without bound.
- Treat free-tier deployment as suitable for hackathon judging, not as a production availability guarantee. Document sleep, quota, retention, and provider-policy risks before publishing a URL.
- If the public deployment is unavailable, the same seeded flow must run locally with the documented local SQLite fallback and no credentials.
