# Non-Functional Requirements

## Reusability

The product must separate source ingestion, mapping, validation, calculation, reconciliation, publication and consumption concerns sufficiently to support understandable reuse.

## Maintainability

Code and documentation must be readable and organized for review and modification.

## Reproducibility

The documented execution path must produce equivalent canonical and consumption outputs from identical inputs and approved rules.

## Extensibility

Compatible source mappings and quality rules must be addable without broad rewrites or loss of existing behavior.

## Reliability and Error Handling

Individual record failures must be distinguishable from source-level and pipeline-level failures.

## Testability

Executable validation must cover core mappings, boundaries, duplicates, reconciliation, snapshots and consumption.

## Usability

Setup and execution instructions must be concise and executable in the supported local environment.

## Portability

The solution must avoid undocumented credentials, live AI dependencies and unnecessary infrastructure.

## Non-Functional Requirements Register

| ID | Category | Requirement | Origin Classification | Priority | Approval Status |
|---|---|---|---|---|---|
| NFR-1 | Reusability | Source ingestion, mapping, validation, calculation and publication concerns must remain sufficiently separated for understandable reuse. | Product requirement | High | Approved prototype |
| NFR-2 | Maintainability | Code must be readable and organized with meaningful names and concise documentation. | Engineering requirement | High | Approved prototype |
| NFR-3 | Maintainability | Mappings and quality rules must be traceable to approved requirements and decisions. | Governance requirement | High | Approved prototype |
| NFR-4 | Reproducibility | A documented execution path must run the product reproducibly. | Product requirement | High | Approved prototype |
| NFR-5 | Reproducibility | Repeated full-snapshot processing with unchanged approved inputs and rules must produce equivalent product results. | Approved recurring-processing policy | High | Approved prototype |
| NFR-6 | Extensibility | Approved source mapping changes must not require rewriting unrelated ingestion or publication logic. | Product requirement | High | Approved prototype |
| NFR-7 | Extensibility | New approved quality rules must be distinguishable and addable without changing the entire pipeline. | Product requirement | Medium | Approved prototype |
| NFR-8 | Testability | Core canonical mapping behavior must have executable validation. | Engineering requirement | High | Approved prototype |
| NFR-9 | Testability | Trade-value calculation and financial boundaries must have executable validation. | Approved financial policy | High | Approved prototype |
| NFR-10 | Testability | Completeness, validity, uniqueness, reconciliation and consumption behaviors must have executable validation or test scenarios. | Data-quality requirement | High | Approved prototype |
| NFR-11 | Reliability | Missing or unreadable required source files must result in a clear source-level execution failure rather than partial publication. | Approved structural-change policy | High | Approved prototype |
| NFR-12 | Reliability | Malformed individual records must produce record-level quality findings unless an approved source-level rule requires termination. | Product requirement | High | Approved prototype |
| NFR-13 | Reliability | Pipeline-level failures must identify the failed stage and provide actionable error information. | Product requirement | High | Approved prototype |
| NFR-14 | Usability | Setup and execution instructions must be concise and require no undocumented manual intervention. | Product requirement | High | Approved prototype |
| NFR-15 | Portability | The solution must not require undocumented credentials or live external services for recurring processing. | Approved recurring-processing policy | Medium | Approved prototype |
| NFR-16 | Portability | The implementation must avoid unnecessary infrastructure and dependency requirements. | Product constraint | Medium | Approved prototype |
| NFR-17 | Snapshot Safety | A failed required source or incomplete pipeline run must not replace a previously successful snapshot. | Approved snapshot policy | High | Approved prototype |
| NFR-18 | Source Compatibility | An additional unused column or reliably identifiable changed column order may continue processing while missing or renamed required columns trigger controlled handling. | Approved structural-change policy | High | Approved prototype |
| NFR-19 | Regression Safety | Onboarding and activating an approved source must preserve existing processing and consumption behavior except for the approved inclusion of the new source's records. | Approved new-source policy | High | Approved prototype |
