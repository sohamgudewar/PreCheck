# PreCheck Validation Rules

## Rule model
Each service rule has `rule_id`, service, title, description, severity, category, required fields, evaluation type, and blocking flag. Evaluators are deterministic functions selected from an allowlisted registry. They return PASS, WARNING, or FAIL plus checked evidence, plain-language explanation, remediation, and blocking behavior.

## MahaDBT Post-Matric Scholarship PreCheck rules

The runtime uses nine allowlisted deterministic rules. A generative model does not decide eligibility or readiness. For the same evidence and reference date, the same rule results and submission decision are produced.

## MahaDBT Farm Mechanization Subsidy PreCheck rules

The farmer journey uses eight service-specific deterministic rules covering AgriStack Farmer ID and land linkage, Aadhaar-to-7/12 name consistency, the six-month 7/12 freshness window, required-document presence, document types, readability, bank-name review, and extraction confidence. Its seeded scenario starts with three blocking failures and one warning, and the API refuses submission until they are corrected.
| Rule | Check | Severity | Blocking |
|---|---|---:|---:|
| `DOB_MATCH` | Applicant date of birth equals identity evidence | PASS/FAIL | Yes |
| `NAME_MATCH` | Applicant identity name agrees across identity and income evidence | PASS/FAIL | Yes |
| `CERTIFICATE_VALIDITY` | Income certificate exists and is within configured validity window | PASS/FAIL | Yes |
| `REQUIRED_DOCUMENT_PRESENT` | Every mandatory document slot has a selected/processed document | PASS/FAIL | Yes |
| `DOCUMENT_TYPE_MATCH` | Extracted type matches the required slot | PASS/FAIL | Yes |
| `DOCUMENT_READABILITY` | Extraction/readability status meets minimum threshold | PASS/FAIL | Yes |
| `BANK_ACCOUNT_NAME_MATCH` | Bank holder name matches closely enough for safe processing | WARNING/FAIL | Warning in seed |
| `ELIGIBILITY_INCOME_LIMIT` | Declared income is within service-configured limit | PASS/FAIL | Yes |
| `EXTRACTION_CONFIDENCE` | Required fields meet confidence threshold | PASS/WARNING/FAIL | Yes when required field is uncertain |

## Evaluation policy
Name comparison uses normalized case, whitespace, punctuation, and approved initials handling. It must not silently treat materially different names as equal. Date comparison uses ISO-normalized dates. Certificate validity uses an explicit configured issue/expiry rule and a deterministic reference date for the demo. Required fields fail closed when evidence is missing.

The seeded run uses:
- Matching DOB.
- Identity name `Rahul S Patil` versus application/income name `Rahul Sunil Patil`.
- An expired income certificate.
- A bank name that is close but not exact, producing a warning.
- One missing mandatory supporting document.

## Plain-language result template
- **What happened:** direct description of the observed mismatch or missing evidence.
- **Why it matters:** how the issue can delay or prevent processing.
- **How to fix it:** one concrete action, such as replace the certificate or correct the application name.
- **What happens next:** reprocess or re-check instruction.

## Readiness scoring
Start at 100. Apply deterministic deductions:
- Each blocking failure: 12 points.
- Each warning: 6 points.
- Clamp to 0 through 100.
- A readiness status is `READY_TO_SUBMIT` only when every mandatory rule passes and required processing is complete.

The seeded state has three blockers and one warning, so the displayed score is deterministically `100 - (3 x 12) - 6 = 58%`. Tests assert this exact configured result. A high score never enables submission while a blocker exists.

## Result ordering
1. Blocking failures, sorted by user action order.
2. Warnings.
3. Passed checks.

## Re-check behavior
Corrections mark the report stale. The user must process a replacement document where required and explicitly run validation again. A successful run emits `validation_rerun` and creates a new immutable run/result set.
