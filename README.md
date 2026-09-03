# PreCheck

[![Status: Hackathon prototype](https://img.shields.io/badge/status-hackathon_prototype-0F766E)](#limitations)
[![Data: Synthetic](https://img.shields.io/badge/data-synthetic-2563EB)](#what-is-simulated)

PreCheck is an independent civic-tech hackathon prototype that helps citizens identify likely public-service application failures before submission.

> **Disclaimer:** PreCheck is not affiliated with or endorsed by any government authority. All demo data and government-service integrations are simulated.

## Problem

Citizens often discover expired documents, mismatched details, missing certificates, or eligibility problems only after submitting and waiting. The result can be an unclear rejection, another visit, and a restarted application.

## Idea

PreCheck identifies likely problems before submission and explains:

- What happened
- Why it matters
- How to fix it
- What to do next

The current demo implements two configurable services: **MahaDBT Government of India Post-Matric Scholarship PreCheck** and **MahaDBT Farm Mechanization Subsidy PreCheck**. Both are independent representative scenarios based on published requirements, not official MahaDBT implementations.

## Demo

The no-account seeded demo uses fictional applicant Rahul Patil from Maharashtra:

1. Start Rahul’s synthetic demo application
2. Answer eligibility questions
3. Review required documents
4. Process synthetic documents
5. See **Not ready to submit**, three blockers, and the secondary `58%` score
6. Review blockers, warnings, and passed checks
7. Replace the four problematic fixtures
8. Re-run PreCheck and reach **Ready to submit** at `100%`
9. Submit to the mock processing system
10. View the simulated application timeline

No real Aadhaar, PAN, OTP, government credentials, or sensitive personal data is required.

## What Is Deterministic

The judged path uses an allowlisted Python rules registry and fixed synthetic document fields. Name matching, required-document presence, expiry, document type, readability, income eligibility, bank-name review, and extraction confidence return the same result for the same evidence. No paid AI, OCR, storage, or government API is needed.

The seeded application always begins with three blockers and one warning at 58%; applying the four supplied corrections always reaches 100% Ready to submit.

The complete judged path can be switched between English and Marathi. The readiness report also includes a live server-side blocking proof: attempting submission before mandatory issues are fixed must return an HTTP 409 response.

## What Is Simulated

- Rahul Patil’s citizen record and every document
- Document extraction and structured fields
- Identity/document verification boundaries
- Government submission, processing, status, and notifications

Nothing is submitted to a real authority.

## Architecture

The project is a modular monolith with two applications:

- `apps/web`: Next.js, TypeScript, Tailwind CSS, and the mobile-first user journey.
- `apps/api`: FastAPI, Pydantic, SQLAlchemy wiring, Alembic, deterministic validation, and API routes.
- `docs/`: product, architecture, schema, API, validation, demo, failure, and implementation documentation.

The frontend calls the backend for workflow state, document processing, validation, corrections, submission, and timeline data. Business rules are not duplicated in the frontend.

## How Codex Was Used

Codex helped plan and implement the deterministic domain foundation, FastAPI journey, mobile-first Next.js experience, failure recovery, security checks, citizen-facing information hierarchy, remediation copy, transparency page, documentation, and automated regression coverage. Detailed, dated evidence is in [CODEX_BUILD_LOG.md](CODEX_BUILD_LOG.md).

## Run Locally

### Prerequisites

- Node.js 20 or newer
- Python 3.11 or newer
- npm

### Configure the API

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r apps\api\requirements.txt
```

Copy `.env.example` to `.env` if you need to override local defaults. Do not commit `.env` or secrets.

### Start the API

```powershell
Push-Location apps\api
..\..\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000
Pop-Location
```

Health check: `http://127.0.0.1:8000/health`

Interactive API docs are available in development at `http://127.0.0.1:8000/docs`. They are disabled when `ENVIRONMENT=production`.

### Start the web app

In a second terminal:

```powershell
Push-Location apps\web
npm install
npm run dev -- --hostname 127.0.0.1 --port 3000
Pop-Location
```

Open `http://127.0.0.1:3000`.

## Environment Variables

See `.env.example` for the complete starter list:

- `NEXT_PUBLIC_API_BASE_URL`: browser-visible API base URL. In production this must be set; the app does not silently target localhost.
- `NEXT_PUBLIC_SITE_URL`: public web origin used to generate absolute social-preview URLs.
- `ENVIRONMENT`: API environment, normally `development` or `production`.
- `DATABASE_URL`: SQLAlchemy database URL. Local default is SQLite; PostgreSQL is the deployment target.
- `ALLOWED_ORIGINS`: comma-separated web origins. Production rejects wildcard and local-only values.

No paid AI or OCR API key is required. The core flow uses `MockDocumentExtractor` and synthetic fixtures.

## Tests

API tests:

```powershell
& .\.venv\Scripts\python.exe -m pytest apps\api\tests -q
```

Web lint and typecheck:

```powershell
Push-Location apps\web
npm run lint
npm run typecheck
Pop-Location
```

Production web build:

```powershell
Push-Location apps\web
npm run build
Pop-Location
```

Playwright E2E, with API and web servers running:

```powershell
Push-Location apps\web
npm run e2e
Pop-Location
```

The E2E test uses a mobile device profile and covers the seeded failing-to-corrected-to-submitted journey.

## Deployment

The intended free-tier deployment is:

- Web: Vercel or another static/Next.js-compatible host
- API: Render or another free-compatible Python host
- Database: Supabase/PostgreSQL free tier

Provider URLs and credentials belong in environment variables. Run migrations before serving the API. A local SQLite fallback is available for development and rehearsal.

## Limitations

- Phase 3/4 demo sessions use an in-memory backend repository and are lost when the API restarts. Persistent SQLAlchemy repositories are required before a production launch.
- Uploaded files are validated but the core demo uses server-side synthetic fixtures; durable object storage is not yet implemented.
- There is no authentication, real government integration, or real notification delivery.
- Rate limiting and distributed session controls are not yet implemented.
- Both complete demo journeys support English and Marathi and use fictional data.

These limitations are intentional for a reliable, approximately ₹0 hackathon prototype and are tracked in the planning documents.

## Documentation

- [Product specification](docs/PRODUCT_SPEC.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Database schema](docs/DATABASE_SCHEMA.md)
- [API contract](docs/API_CONTRACT.md)
- [Validation rules](docs/VALIDATION_RULES.md)
- [Demo flow](docs/DEMO_FLOW.md)
- [Failure matrix](docs/FAILURE_MATRIX.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md)
- [Codex build log](CODEX_BUILD_LOG.md)
