# PreCheck Product Specification

## Product
PreCheck is an independent civic-tech prototype that helps citizens identify likely public-service application failures before submission. It explains each issue in simple language and gives a concrete correction path.

**Demo disclaimer:** PreCheck is an independent hackathon prototype. It is not affiliated with or endorsed by any government authority. All demo data and government-service integrations are simulated.

## Hackathon outcome
The judging flow is a no-account, mobile-first journey for two configurable services: **MahaDBT Government of India Post-Matric Scholarship PreCheck** and **MahaDBT Farm Mechanization Subsidy PreCheck**. Each representative scenario is based on published requirements and does not claim to describe a real applicant. Seeded fictional applicants start with realistic validation failures, correct them, re-run checks, reach 100% readiness, and submit to a simulated processing system.

## Users and design goals
- Indian citizens using low-cost Android phones.
- Limited technical literacy and limited time.
- Mobile viewport target: 360px and up.
- Complete English and Marathi copy for the judged citizen path.
- Large touch targets, visible focus, keyboard access, high contrast, low payload size, and recoverable errors.

## Core journey
1. Landing page communicates the promise and disclaimer.
2. Start Demo creates or resumes the seeded fictional session.
3. The user selects Rahul’s scholarship journey or Sunita’s farm-mechanization subsidy journey.
4. User answers a short eligibility questionnaire.
5. Required documents are shown with status and purpose.
6. Synthetic documents are selected or uploaded.
7. Mock processing extracts structured fields with confidence values.
8. Deterministic validation rules produce pass, warning, or fail results.
9. Readiness report groups blockers, warnings, and passed checks.
10. Issue details explain what happened, why it matters, how to fix it, and what happens next.
11. User applies guided corrections or replaces a synthetic document.
12. Re-check produces Ready to Submit at 100% when all mandatory rules pass.
13. User submits to the mock government adapter.
14. A simulated timeline shows submission and processing events.
15. User can restart and create a fresh demo.

## Seeded demo applicant
- Name: Rahul Patil
- Date of birth: 14 June 2002
- State: Maharashtra
- Identifiers: fictional fixture identifiers only
- Initial intentional issues: identity/income name mismatch, expired income certificate, bank holder name discrepancy, and missing supporting document.
- Expected initial readiness: approximately 58%; exact score is defined by the scoring specification and covered by tests.
- Expected corrected state: 100%, Ready to Submit.

## Functional scope
### In scope
- One service definition with isolated service rules.
- Eligibility answers and required-document checklist.
- Synthetic fixture selection and guarded file validation.
- Mock extraction with success, low-confidence, and failure fixtures.
- Deterministic validation and transparent scoring.
- Guided corrections and repeat validation.
- Simulated submission, status events, reset, and resume.
- Audit events without document contents or unnecessary PII.
- About/transparency page.

### Out of scope
- Real Aadhaar, PAN, OTP, credentials, or government APIs.
- Production identity verification or legally binding eligibility decisions.
- Account creation for the demo.
- Paid OCR or paid AI as a required dependency.
- Dozens of services, multilingual translation, or live notifications.

## Success criteria
- A clean deployment can start the seeded demo without authentication.
- The failing and corrected paths are deterministic and demonstrable.
- Refreshing or resuming preserves the session state.
- Submission is blocked while any mandatory blocker remains, regardless of score.
- Every visible control has a working state, loading state, error state, or clear disabled reason.
- The critical Playwright journey passes at a 360px viewport.
