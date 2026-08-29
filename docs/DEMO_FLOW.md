# PreCheck Demo Flow

## Judge path
The complete demo is designed for a phone-sized browser and takes a few minutes.

1. **Landing:** show “Know what will fail before you submit.” and the independent prototype disclaimer. Tap **Start Demo**.
2. **Service:** choose Rahul’s Post-Matric Scholarship or Sunita’s Farm Mechanization Subsidy. Explain that both people and all documents are fictional and the scenarios are based on published requirements. Continue.
3. **Eligibility:** show short, typed questions. Use seeded Rahul Patil answers, including Maharashtra and eligible income.
4. **Checklist:** show required identity, income certificate, bank proof, and supporting document slots.
5. **Documents:** select the seeded synthetic failing fixtures. Do not require real uploads.
6. **Processing:** show progress, then extracted display-safe fields and confidence.
7. **Readiness:** show approximately 58%, passed checks, blockers, and warning.
8. **Server proof:** try the blocked submission and show the API rejection before changing any document.
9. **Issue detail:** open each blocker to see what happened, why it matters, how to fix it, and what happens next.
10. **Corrections:** replace identity/income fixtures with corrected synthetic versions, select the missing supporting document, and update bank details through the guided controls.
11. **Recovery proof:** refresh once and show the same server-reported journey restored from the opaque session id.
12. **Re-check:** process replacements if needed, run validation, and show 100% / Ready to Submit.
13. **Trust boundary:** explain that each service has its own allowlisted deterministic rules—not a generative eligibility decision—which produce the readiness result.
14. **Submit:** confirm the clearly simulated submission.
15. **Timeline:** show submitted, validation record attached, received, automated checks completed, and accepted for processing.
16. **Language:** switch to Marathi and show that the judged citizen path remains usable.
17. **Restart:** reset to a fresh seeded failing session.

## Seed fixture map
- `identity_mismatch`: Rahul S Patil.
- `income_expired_mismatch`: Rahul Sunil Patil, expired.
- `bank_name_close`: slightly different holder name.
- `supporting_document_missing`: empty caste-certificate slot.
- `identity_corrected`, `income_current_corrected`, `bank_corrected`, and `supporting_document_valid`: corrected synthetic fixtures.
- `wrong_type`, `unreadable`, `low_confidence`, and `extraction_failure`: edge-case fixtures.

## Resume behavior
The client stores only the opaque session id and last route. On refresh, it fetches the session projection and resumes at the server-reported step. If the session expires, the UI offers a new seeded demo. Retryable processing and validation calls can be repeated safely.

## Presentation labels
Use labels such as “Simulated document”, “Mock processing”, “Demo result”, and “Simulated government processing timeline”. Never imply that a real application was filed or a real authority checked the data.

## Reliability checklist
- Seed creation is idempotent and deterministic.
- Fixture selection is server-allowlisted.
- Corrections are reversible within the demo session.
- Submit is disabled and server-rejected before readiness.
- Refresh is tested at every major step.
- Reset returns to the initial failing state.
