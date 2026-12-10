# Non-Functional Requirements

## Reusability

The data product must separate source ingestion, mapping, validation, calculation, consumption, and execution concerns sufficiently to support understandable reuse.

## Maintainability

Code and documentation must be readable and organized for review and modification by another engineer.

## Reproducibility

The documented execution path must produce reproducible assessment results from the supplied or committed synthetic inputs.

## Extensibility

Source mappings and quality rules must be structured to support limited future additions without broad rewrites.

## Reliability and Error Handling

Record-level data-quality failures must be distinguishable from pipeline-level execution failures.

## Testability

Basic automated tests or executable validation checks must cover core transformations and applicable quality rules.

## Usability

Setup and execution instructions must be concise and executable in the assessment environment.

## Portability

The solution must avoid undocumented credentials, live services, production infrastructure, and unnecessary dependencies.

## Non-Functional Requirements Register

| ID | Category | Requirement | Authoritative Source | Origin Classification | Priority | Acceptance Criteria Reference | Approval Status |
|---|---|---|---|---|---|---|---|
| NFR-1 | Reusability | Source ingestion, mapping, validation, calculation, and publication concerns must remain separable enough for understandable reuse. | `assessment.md` — lightweight reusable Trade Data Product | Derived | High | AC-9, AC-12 | Proposed |
| NFR-2 | Maintainability | Code must be readable and organized, with meaningful names and concise documentation. | `assessment.md` — Part D | Explicit | High | AC-12 | Proposed |
| NFR-3 | Maintainability | Mapping and quality rules must be traceable to their requirement identifiers and human approval status. | Human-directed governance objective | Human-directed | Medium | AC-10, AC-11 | Proposed |
| NFR-4 | Reproducibility | A documented execution command or procedure must run the assessment solution reproducibly. | `assessment.md` — Part D | Explicit | High | AC-12, AC-13 | Proposed |
| NFR-5 | Reproducibility | Repeated execution with unchanged approved inputs and rules must produce the same assessment result. | Human-directed engineering quality objective | Human-directed | Medium | AC-12 | Proposed |
| NFR-6 | Extensibility | Source mapping changes must be possible without rewriting unrelated ingestion or publication logic. | Lightweight design objective | Proposed enhancement | Medium | AC-12 | Proposed |
| NFR-7 | Extensibility | New approved quality rules must be distinguishable and addable without changing the entire pipeline. | Lightweight design objective | Proposed enhancement | Medium | AC-12 | Proposed |
| NFR-8 | Testability | Core canonical mapping behavior must have basic executable validation. | `assessment.md` — Part D | Explicit | High | AC-12 | Proposed |
| NFR-9 | Testability | Trade value calculation must have executable validation after the calculation rule is approved. | `assessment.md` — canonical trade value | Derived | High | AC-7, AC-12 | Requires human approval |
| NFR-10 | Testability | Applicable completeness, validity, uniqueness, and reconciliation behaviors must have executable validation or test scenarios. | `assessment.md` — quality checks and Part D tests | Derived | High | AC-5, AC-12 | Proposed |
| NFR-11 | Reliability | A missing or unreadable input file must result in a clear execution failure rather than partial silent processing. | `assessment.md` — appropriate error handling | Derived | High | AC-14 | Proposed |
| NFR-12 | Reliability | Malformed source records must be handled as record-level quality findings unless an approved pipeline rule requires termination. | Human-directed refinement | Human-directed | High | AC-5, AC-14 | Requires human approval |
| NFR-13 | Reliability | Pipeline-level failures must identify the failed stage and provide an actionable error message. | `assessment.md` — appropriate error handling | Derived | High | AC-14 | Proposed |
| NFR-14 | Usability | Setup and execution instructions must be concise and require no undocumented manual intervention. | `assessment.md` — Part D | Explicit | High | AC-13 | Proposed |
| NFR-15 | Portability | The solution must not require undocumented credentials or live external services. | Human-directed assessment constraint | Proposed constraint | Medium | AC-13 | Proposed |
| NFR-16 | Portability | The implementation must avoid unnecessary infrastructure and dependency requirements. | Human-directed assessment scope constraint | Proposed constraint | Medium | AC-13 | Proposed |
| NFR-17 | Scope | The requirements package must remain proportionate to the assessment's two-to-three-hour completion constraint. | `assessment.md` — estimated effort | Explicit scope | Medium | AC-13 | Proposed |
