# Workflow

![Workflow](workflow.svg)

```mermaid
flowchart LR
  A[Candidate opens careers portal] --> B[Submits application form]
  B --> C{Django validation}
  C -- invalid --> B
  C -- duplicate active application --> D[409 / form error, nothing saved]
  C -- valid --> E[(SQLite: save + unique reference HC-YYYY-NNNN)]
  E --> F[Confirmation page with reference]
  E --> G[Acknowledgement draft: template, AI optional]
  G --> H{Email backend}
  H -- console --> I[status: draft - printed, not delivered]
  H -- SMTP ok --> J[status: sent]
  H -- error --> K[status: failed, error stored, application kept]
  E --> L[HR notification created]
  L --> M[Dashboard notification; optional HR email]
  E --> N[HR dashboard]
  N --> O[HR reviews + updates status]
  O --> P[(StatusChange history)]
```

## Duplicate policy
One *active* application per email address (case-insensitive) and position. Rejected or Hired applications do not block a new one. Enforced in the service layer and by a conditional unique constraint in SQLite.

## Status rules
Received -> Under Review -> Shortlisted -> Interview Scheduled -> Hired. Stages may be skipped forward (HR can shortlist directly from Received), Rejected is allowed from any open stage, Hired only from Interview Scheduled, and Rejected/Hired are final. Every change stores who, when and an optional note.

## Partial failures
`process_new_application` commits the application first. The acknowledgement step and the HR notification step then run in separate `try` blocks, so one failing cannot undo or block the other.
