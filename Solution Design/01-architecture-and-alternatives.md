# Architecture and Alternatives

## Scope

This document defines the proposed logical architecture for the lightweight Trade Data Product, identifies major processing components, and records the approved implementation technology direction.

## Architectural Constraints

- Run locally and reproducibly from documented commands.
- Keep the proof of concept appropriately lightweight while preserving reusable boundaries.
- Preserve source lineage and canonical traceability.
- Keep runtime processing independent of live AI or external services.
- Separate canonical trade records from quality findings and correction events.
- Keep record-level quality failures distinct from pipeline-level failures.
- Avoid cross-currency monetary aggregation without approved FX conversion.
- Execute approved rules deterministically.

## Confirmed Technology Stack

| Layer | Technology | Rationale | Status |
|---|---|---|---|
| Language | Python | Readable, lightweight and suitable for the reusable proof-of-concept | Approved |
| Source and output files | CSV | Directly supports the supplied schemas and portable local output | Approved |
| Configuration and evidence | JSON and Markdown | Supports traceable mapping proposals and human-readable documentation | Approved |
| Decimal arithmetic | Python `Decimal` | Avoids uncontrolled binary floating-point behavior | Approved |
| Automated testing | `pytest` | Provides basic unit and executable validation tests | Approved |
| Data quality execution | Python | Keeps validation logic readable and independently testable | Approved |
| Consumption | Python CSV output or SQL-equivalent query | Supports one currency-safe reuse example | Approved |
| AI runtime | None required | Operational pipeline remains deterministic and independent of an LLM | Approved |

## Logical Architecture

```mermaid
flowchart LR
    SA[Source A CSV] --> IA[Source A Adapter]
    SB[Source B CSV] --> IB[Source B Adapter]
    IA --> M[Approved Mapping Configuration]
    IB --> M
    M --> T[Canonical Transformation]
    T --> Q[Data Quality Engine]
    Q --> D[Disposition Engine]
    D --> P[Published Records]
    D --> X[Quarantined Records]
    D --> E[Excluded Duplicates]
    Q --> F[Findings and Corrections]
    P --> C[Reconciliation]
    X --> C
    E --> C
    F --> C
    P --> O[Consumption Output]
    C --> S[Execution Summary]
```

## Component Responsibilities

| Component | Responsibility |
|---|---|
| Source adapters | Read Source A and Source B CSV inputs and assign source provenance |
| Mapping configuration | Hold approved source-to-canonical mappings |
| Transformation engine | Apply canonical mappings and approved deterministic normalization |
| Decimal calculation component | Convert numbers and calculate trade value exactly |
| Currency component | Trim and uppercase currency codes; validate against an approved reference |
| Data-quality engine | Apply completeness, validity, uniqueness and consistency rules |
| Disposition engine | Assign Published, Quarantined or Excluded to every input record |
| Reconciliation engine | Reconcile inputs to the three final dispositions |
| Consumption engine | Produce the currency-safe consumption example |
| Execution runner | Orchestrate processing and report pipeline failures |
| AI onboarding workflow | Generate and validate mapping proposals outside runtime processing |

## Alternative Approaches

| Alternative | Prototype Suitability | Decision |
|---|---|---|
| Python and CSV | Approved |
| Python and SQLite | Optional only if testing benefits justify it |
| SQL-only pipeline | Rejected as the sole implementation |
| Notebook | Rejected |
| Live LLM in runtime | Rejected |
| Warehouse or orchestration platform | Rejected |

## Processing Stages

1. Read approved source CSV files.
2. Assign source-system provenance.
3. Apply approved mapping configuration.
4. Normalize approved text and currency fields.
5. Convert quantity and price using `Decimal`.
6. Apply completeness and validity findings.
7. Apply correction rules and revalidate where applicable.
8. Evaluate duplicate and composite-key behavior.
9. Assign exactly one final disposition.
10. Reconcile all inputs.
11. Publish canonical records and a currency-safe consumption output.

## Failure Handling

Pipeline failures stop execution with a stage-specific actionable error. Record-level failures are findings that lead to correction, quarantine or exclusion and remain included in reconciliation.

## Requirements Mapping

| Requirement ID | Design Decision | Design Component | Status |
|---|---|---|---|
| BR-1, BR-2 | Common canonical processing for both sources | Adapters and transformation engine | Designed |
| FR-1 to FR-5 | Read and map both schemas | Source adapters and mapping configuration | Designed |
| FR-13 to FR-15 | Publish and reconcile all records | Output and reconciliation components | Designed |
| FR-16 | Currency-safe consumption | Consumption engine | Designed |
| FR-18 to FR-19 | Separate AI proposals from runtime execution | AI workflow boundary | Designed |
| FR-20 to FR-23 | Testing, setup and error handling | Execution runner and pytest suite | Designed |
| NFR-1 to NFR-17 | Modular, portable, reproducible implementation | Logical architecture | Designed |
| PAC-1 to PAC-14 | Observable outputs for product validation | Complete architecture | Verification pending |
