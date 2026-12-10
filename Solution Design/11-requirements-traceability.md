# Product Requirements Traceability

## Scope

Map business needs and approved product requirements to solution design, implementation components and product validation evidence.

This document provides product validation traceability.

## Traceability Model

```text
Business need
  -> Product requirement
  -> Solution design component
  -> Implementation component
  -> Product verification evidence
```

## Requirements-to-Design Matrix

| Requirement ID | Requirement Summary | Design Artifact | Design Component | Validation Reference | Status |
|---|---|---|---|---|---|
| BR-1 | Consistent consumption across sources | 01, 02, 03 | Adapters and canonical engine | Canonical output validation | Designed |
| BR-2 | Canonical trade model | 02 | Canonical entity | Canonical schema tests | Designed |
| BR-3 | Source provenance | 02, 03 | `source_system` enrichment | Source lineage tests | Designed |
| BR-4, BR-5 | Reusable consumption and traceable quality | 06, 07 | Consumption and reconciliation | Reconciliation and aggregation tests | Designed |
| FR-1 to FR-5 | Source ingestion and mapping | 01, 03 | Source adapters and mapping configuration | Source ingestion tests | Designed |
| FR-6 to FR-10 | Standardization and trade value | 02, 03, 04 | Transformation engine | Transformation and calculation tests | Partly pending financial approval |
| FR-11 to FR-15 | Quality, disposition and reconciliation | 04, 06 | Quality and disposition engines | Quality and reconciliation tests | Designed |
| FR-16 | Business consumption | 07 | Consumption engine | Currency-safe aggregation tests | Designed |
| FR-17 | Mapping documentation | 03 | Mapping contract | Mapping review and tests | Designed |
| FR-18 to FR-19 | AI-assisted source onboarding | 08 | AI onboarding workflow | Proposal review and governance tests | Designed |
| FR-20 to FR-23 | Tests, setup and error handling | 09 | pytest suite and execution runner | Executable quality evidence | Designed |
| DR-1 to DR-26 | Canonical data contract and calculation | 02, 03, 04, 07 | Data model and engines | Canonical and financial tests | Partly pending approval |
| DQR-1 to DQR-27 | Data-quality and reconciliation | 04, 05, 06 | Quality and reconciliation | Quality and reconciliation tests | Designed |
| NFR-1 to NFR-17 | Engineering quality | 01, 09 | Architecture and operations | Maintainability and reproducibility evidence | Designed |
| AIGR-1 to AIGR-15 | AI governance | 08 | AI workflow | AI proposal and approval evidence | Designed |

## Design-to-Verification Matrix

| Design Component | Requirements | Product Verification Evidence | Status |
|---|---|---|---|
| Source ingestion | FR-1 to FR-4 | Source read and record-count results | Pending implementation |
| Canonical mapping | FR-5 to FR-9 | Canonical schema and field-mapping tests | Pending implementation |
| Numeric normalization | FR-7, DR-13 to DR-17 | Decimal conversion and boundary tests | Pending approval and implementation |
| Quality handling | FR-11, DQR-1 to DQR-14 | Finding and disposition tests | Pending approval and implementation |
| Duplicate handling | FR-12, DQR-15 to DQR-19 | Composite-key and duplicate test matrix | Pending implementation |
| Canonical output | FR-13, DR-22 to DR-24 | Output schema and row validation | Pending implementation |
| Trade value | FR-10, DR-18 to DR-21 | Independently calculated financial test results | Pending financial approval |
| Consumption | FR-16, DR-25 to DR-26 | Currency-safe aggregation output | Pending approval and implementation |
| Mapping documentation | FR-17 | Mapping review and tests | Designed |
| AI demonstration | FR-18 to FR-19 | Human-reviewed AI evidence and governance tests | Pending tool and evidence execution |
| Engineering quality | FR-20 to FR-23 | Test suite, setup instructions and error tests | Pending implementation |

## Unresolved Requirements

| Requirement or Area | Unresolved Decision |
|---|---|
| DR-14 to DR-21 | Numeric precision, rounding and financial boundary outcomes |
| DQR-8 | Supported-currency reference and unsupported-code behavior |
| DQR-14 | Exact Quarantine and Excluded policy details |
| FR-10 | Trade-value calculation outcome after financial approval |
| FR-16 | Final measure naming and primary consumption presentation |
| AIGR-2 | AI tool selection and evidence format |

## Coverage Principles

- Every approved product requirement should map to at least one design component.
- Every material design component should support one or more approved requirements.
- Verification evidence must be based on actual execution.
- Planned functionality must remain distinguished from implemented functionality.
- No requirement is implemented or tested until implementation and quality evidence exist.
