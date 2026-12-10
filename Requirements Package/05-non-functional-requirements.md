# Non-Functional Requirements

## Reusability

The product must separate source ingestion, mapping, validation, calculation, consumption and execution concerns sufficiently to support understandable reuse.

## Maintainability

Code and documentation must be readable and organized for review and modification by another engineer.

## Reproducibility

The documented execution path must produce reproducible product results from approved inputs and configuration.

## Extensibility

Source mappings and quality rules must be structured to support limited future additions without broad rewrites.

## Reliability and Error Handling

Record-level data-quality failures must be distinguishable from pipeline-level execution failures.

## Testability

Basic automated tests or executable validation checks must cover core transformations and applicable quality rules.

## Usability

Setup and execution instructions must be concise and executable in the supported local environment.

## Portability

The solution must avoid undocumented credentials, live services, production infrastructure and unnecessary dependencies.

## Non-Functional Requirements Register

| ID | Category | Requirement | Origin Classification | Priority | Approval Status |
|---|---|---|---|---|---|
| NFR-1 | Reusability | Source ingestion, mapping, validation, calculation and publication concerns must remain separable enough for understandable reuse. | Product requirement | High | Proposed |
| NFR-2 | Maintainability | Code must be readable and organized, with meaningful names and concise documentation. | Engineering requirement | High | Proposed |
| NFR-3 | Maintainability | Mapping and quality rules must be traceable to approved requirements and decisions. | Governance requirement | Medium | Proposed |
| NFR-4 | Reproducibility | A documented execution command or procedure must run the product reproducibly. | Product requirement | High | Proposed |
| NFR-5 | Reproducibility | Repeated execution with unchanged approved inputs and rules must produce the same product result. | Engineering requirement | Medium | Proposed |
| NFR-6 | Extensibility | Source mapping changes must be possible without rewriting unrelated ingestion or publication logic. | Product enhancement | Medium | Proposed |
| NFR-7 | Extensibility | New approved quality rules must be distinguishable and addable without changing the entire pipeline. | Product enhancement | Medium | Proposed |
| NFR-8 | Testability | Core canonical mapping behavior must have executable validation. | Engineering requirement | High | Proposed |
| NFR-9 | Testability | Trade-value calculation must have executable validation after the calculation rule is approved. | Data and engineering requirement | High | Requires human approval |
| NFR-10 | Testability | Completeness, validity, uniqueness and reconciliation behaviors must have executable validation or test scenarios. | Data-quality requirement | High | Proposed |
| NFR-11 | Reliability | Missing or unreadable input must result in a clear execution failure rather than partial silent processing. | Product requirement | High | Proposed |
| NFR-12 | Reliability | Malformed source records must be handled as record-level quality findings unless an approved pipeline rule requires termination. | Product requirement | High | Requires human approval |
| NFR-13 | Reliability | Pipeline-level failures must identify the failed stage and provide actionable error information. | Product requirement | High | Proposed |
| NFR-14 | Usability | Setup and execution instructions must be concise and require no undocumented manual intervention. | Product requirement | High | Proposed |
| NFR-15 | Portability | The solution must not require undocumented credentials or live external services. | Product constraint | Medium | Proposed |
| NFR-16 | Portability | The implementation must avoid unnecessary infrastructure and dependency requirements. | Proof-of-concept constraint | Medium | Proposed |
