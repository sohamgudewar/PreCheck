# Codex Build Log

This document records meaningful Codex-assisted work for the Build What Moves India hackathon prototype. It is intentionally created before implementation so subsequent entries can be tied to concrete changes and verification.

## Initial planning entry
- Reviewed the full product, architecture, security, demo, testing, and deployment requirements.
- Identified the smallest demonstrable vertical slice: one configurable Citizen Benefit Application service, a seeded fictional applicant, deterministic rules, mock extraction, corrections, simulated submission, and timeline.
- Chose a modular monolith with separate Next.js and FastAPI applications and PostgreSQL as the deployment target.
- Kept paid AI and government APIs optional and outside the core path.
- Created the initial planning set: product specification, architecture, schema, API contract, validation rules, demo flow, failure matrix, and implementation plan.

## 2026-08-21: Phase 2 deterministic domain foundation
- Prompt or request summary: Implement Phase 2 with priority on the validation engine, seeded demo fixtures, and tests for every rule and readiness scoring.
- Files changed: `apps/api/app/domain/` and `apps/api/tests/`.
- Architectural decision or implementation result: Added a pure, allowlisted evaluator registry, immutable evidence/result models, a configurable Citizen Benefit Application service definition, deterministic mock extraction, and failing/corrected Rahul Patil fixtures. The seeded report is three blockers plus one warning at exactly 58%; the corrected report is Ready to Submit at 100%.
- Tests, debugging, or refactoring performed: Added rule coverage, score/status assertions, result ordering checks, synthetic fixture determinism, wrong document type, DOB mismatch, and low-confidence extraction tests. Fixed the bank-name proximity heuristic after the first test run classified `Rahul S. Patil` as a failure.
- Verification outcome: `27 passed` with pytest; Python domain modules compiled successfully; no API or frontend workflow was added in this phase.

## Planned Codex contribution log
Add dated entries during implementation using this format:

### YYYY-MM-DD: Short task title
- Prompt or request summary:
- Files changed:
- Architectural decision or implementation result:
- Tests, debugging, or refactoring performed:
- Verification outcome:

### 2026-08-21: Phase 3 backend API journey
- Prompt or request summary: Implement every Phase 3 backend endpoint and prove the happy path without the frontend.
- Files changed: `apps/api/app/api_routes.py`, `apps/api/app/api_schemas.py`, `apps/api/app/api_state.py`, `apps/api/app/main.py`, and `apps/api/tests/test_api.py`.
- Architectural decision or implementation result: Added typed FastAPI routes for sessions, services, eligibility, documents, processing, validation, corrections, simulated submission, and timeline. Used an in-memory demo repository for request-to-request reliability while deferring persistent entity migrations; the limitation is documented in `ARCHITECTURE.md`.
- Tests, debugging, or refactoring performed: Exercised every route, the blocked seeded report, all four corrections, re-validation at 100%, submission, timeline, upload success, unsupported type, oversized file, stable errors, reset, and resume.
- Verification outcome: `31 passed` before the positive upload assertion; the suite is rerun after this entry.

### 2026-08-21: Phase 4 mobile-first connected journey
- Prompt or request summary: Implement the frontend journey for a 360px mobile viewport using the real backend rather than duplicated client logic.
- Files changed: `apps/web/src/app/page.tsx`, `apps/web/src/app/globals.css`, `apps/api/app/config.py`, and `.env.example`.
- Architectural decision or implementation result: Added a single API-driven journey coordinator with session resume in browser storage, explicit loading/error states, real document/validation/correction/submission calls, and a restrained civic UI. Added both `localhost` and `127.0.0.1` to the development CORS defaults after browser preflight exposed the mismatch.
- Tests, debugging, or refactoring performed: Ran web lint, production build, editor diagnostics, live browser flow at 360px, initial 58% report, four corrections, 100% readiness, simulated submission, and timeline screenshot verification.
- Verification outcome: The live browser journey completed successfully against FastAPI; temporary API and web servers were stopped after verification.

### 2026-08-21: Phase 5 seeded demo acceptance
- Prompt or request summary: Run the full seeded demo and prove that intentional failures can be corrected to 100% Ready to Submit.
- Files changed: `apps/web/src/app/page.tsx`.
- Architectural decision or implementation result: Resume hydration now reloads the latest report, document checklist, or submitted timeline from the backend instead of restoring only a route.
- Tests, debugging, or refactoring performed: At a 360px viewport, started a fresh seeded demo, verified `58%` with three blockers and one warning, refreshed the failing report, corrected all four issues, re-checked at `100%`, submitted, refreshed the timeline, and restarted the demo.
- Verification outcome: The full live browser acceptance path passed against FastAPI and Next.js. Only non-blocking Next development warnings appeared for dev tooling/font preload.

### 2026-08-21: Failure matrix execution and recovery fixes
- Prompt or request summary: Execute the entire failure matrix and fix broken states, dead buttons, overflow, confusing recovery, race conditions, and refresh/resume problems.
- Files changed: `apps/api/app/domain/extractor.py`, `apps/api/app/api_schemas.py`, `apps/api/app/api_routes.py`, `apps/api/tests/test_api.py`, `apps/web/src/app/page.tsx`, and `FAILURE_MATRIX.md`.
- Architectural decision or implementation result: Added deterministic extraction, unreadable, validation-outage, and submission-outage paths. Added frontend retry actions, preserved resume failures for retry, and disabled duplicate correction requests while busy.
- Tests, debugging, or refactoring performed: Added matrix tests for unreadable evidence and previous-report preservation; executed the live browser network outage/retry path, seeded failure path, 360px correction path, report refresh, timeline refresh, and restart path.
- Verification outcome: Backend suite passed with `34 passed`; frontend lint/build and diagnostics passed; live browser recovery and seeded demo checks passed.

### 2026-08-21: Public release audit
- Prompt or request summary: Audit security, accessibility, performance, environment handling, logging, API validation, error handling, and mobile responsiveness without unnecessary dependencies.
- Files changed: `apps/api/app/main.py`, `apps/api/app/config.py`, `apps/api/app/api_routes.py`, `apps/api/tests/test_api.py`, `apps/web/src/app/page.tsx`, and `apps/web/src/app/globals.css`.
- Architectural decision or implementation result: Added security response headers, production CORS validation, production API-doc suppression, MIME signature and extension checks, filename sanitization, production-safe API configuration, interactive eligibility controls, retryable errors, and mobile text wrapping guards.
- Tests, debugging, or refactoring performed: Ran backend tests, web lint/build, diagnostics, `npm audit --omit=dev --audit-level=high`, live API/web smoke tests, and 360px browser checks.
- Verification outcome: `36 passed`, `0 vulnerabilities`, successful production build, no editor diagnostics, and successful mobile smoke test. Known limitations remain documented: in-memory demo sessions and the Next dev-only parent lockfile warning.

## Evidence standard
Entries should describe decisions and outcomes rather than claim work that was not performed. Include test commands and results when available. Never include secrets, real citizen data, credentials, or raw document contents.

### 2026-08-24: Citizen-first product improvement pass
- Prompt or request summary: Audit the existing prototype against “Rethink a public-service experience from the everyday citizen’s point of view,” then improve only missing positioning, UX, demo-story, transparency, mobile, and test coverage.
- Files changed: citizen UI and styles in `apps/web/src/app/`, the About & Transparency route, primary Playwright journey, citizen-facing API timeline copy, API assertions, root README, and this build log.
- Architectural decision or implementation result: Preserved the deterministic rules engine, seeded 58% scenario, four-fixture correction flow, API boundaries, readiness calculation, session resume, simulated submission, and timeline. Reframed the journey around fictional Rahul Patil; made Ready/Not Ready primary; added document purpose/validity guidance, expandable comparison evidence, explicit correction confirmations, a success checklist, and consistent Demo / Simulated labels.
- Tests, debugging, or refactoring performed: Updated the exact judge-facing E2E flow and added 360x800, 390x844, and 412x915 horizontal-overflow checks. Full verification results are recorded after the suite completes.
- Verification outcome: Frontend lint and TypeScript passed; the Next.js production build passed and prerendered `/` and `/about`; backend/API tests passed with `36 passed`; Playwright passed the primary Rahul flow plus 360x800, 390x844, and 412x915 overflow checks with `4 passed`. The only build message was the previously documented, non-blocking parent-lockfile warning from Next.js.
