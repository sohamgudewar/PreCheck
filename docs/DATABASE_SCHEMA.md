# PreCheck Database Schema

## Principles
Use UUID primary keys, UTC timestamps, explicit foreign keys, and enums or constrained strings for statuses. Keep extracted evidence separate from user-entered application values. Never persist raw document contents in audit logs.

## Tables
### `demo_sessions`
`id`, `status`, `seed_key`, `current_step`, `created_at`, `updated_at`, `expires_at`, `version`.

### `services`
`id`, `slug`, `name`, `description`, `active`, `config_version`, `created_at`.

### `applications`
`id`, `session_id`, `service_id`, `status`, `applicant_id`, `created_at`, `updated_at`, `submitted_at`.

### `applicants`
`id`, `application_id`, `full_name`, `date_of_birth`, `state_code`, `fictional_identifier`, `created_at`, `updated_at`.

### `eligibility_answers`
`id`, `application_id`, `question_key`, `answer_value`, `source`, `created_at`, `updated_at`.

### `documents`
`id`, `application_id`, `document_key`, `display_name`, `expected_type`, `source`, `storage_key`, `mime_type`, `size_bytes`, `status`, `uploaded_at`, `updated_at`.

`source` distinguishes seeded fixture, user-selected fixture, and upload. `status` covers required, selected, processing, processed, replacement-needed, and deleted.

### `extracted_fields`
`id`, `document_id`, `field_key`, `normalized_value`, `display_value`, `confidence`, `status`, `extractor_name`, `extracted_at`.

Values are scoped to a document and may be redacted from operational logs.

### `validation_rules`
`id`, `rule_id`, `service_id`, `title`, `description`, `severity`, `category`, `evaluation_type`, `required_fields`, `blocking`, `active`, `version`.

The executable evaluator registry remains code-owned; this table stores rule metadata when persistence is useful.

### `validation_runs`
`id`, `application_id`, `trigger`, `status`, `started_at`, `completed_at`, `rule_version`.

### `validation_results`
`id`, `validation_run_id`, `rule_id`, `outcome`, `checked`, `evidence`, `why_it_matters`, `remediation`, `blocks_submission`, `confidence`, `created_at`.

### `readiness_assessments`
`id`, `validation_run_id`, `score`, `status`, `blocking_count`, `warning_count`, `passed_count`, `created_at`.

`status` is `NOT_READY` or `READY_TO_SUBMIT`; score never overrides blocking count.

### `submissions`
`id`, `application_id`, `adapter_name`, `external_reference`, `status`, `submitted_at`, `updated_at`, `failure_reason`.

### `application_status_events`
`id`, `submission_id`, `status`, `message`, `occurred_at`, `sequence`.

### `audit_events`
`id`, `session_id`, `application_id`, `event_type`, `actor`, `metadata_json`, `created_at`.

Metadata is allowlisted and must exclude document bytes, credentials, and raw sensitive values.

## Relationships
- One session has one demo application for the seeded flow.
- One service has many applications and rules.
- One application has one applicant, many answers, documents, validation runs, and at most one active submission.
- One document has many extracted fields.
- One validation run has many results and one readiness assessment.
- One submission has many ordered status events.

## Indexes and constraints
- Unique `services.slug`.
- Unique `(application_id, document_key)` for the active document slot.
- Unique `(application_id, question_key)`.
- Unique `(validation_run_id, rule_id)`.
- Unique `(submission_id, sequence)`.
- Index session/application foreign keys and current statuses.
- Check confidence is between 0 and 1 and score is between 0 and 100.

## Migration and seed policy
Alembic owns schema changes. A repeatable seed command creates the service, rule metadata, and deterministic Rahul Patil fixture. Seed data must be safe to reset and must never use real citizen records.
