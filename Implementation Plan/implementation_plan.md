# Trade Data Product — Implementation Plan

## Status

Package 3 — Implementation Planning.

This document translates the approved Requirements and Solution Design Packages into a sequenced implementation plan. It does not authorize synthetic fixture creation, implementation code, dependency installation or Git operations.

## 1. Implementation Strategy

Implement a modular, local Python proof of concept using:

- Python
- CSV source and output files
- Python `Decimal` for exact decimal arithmetic
- JSON for approved mapping and configuration
- `pytest` for automated validation
- Markdown for product and operational documentation

The implementation will follow a configuration-driven pipeline:

```text
Source adapters
  -> approved mappings
  -> canonical transformation
  -> data quality and corrections
  -> duplicate and identifier evaluation
  -> final disposition
  -> reconciliation
  -> canonical publication
  -> currency-safe consumption
```

AI-assisted source mapping is a separate proposal-and-approval workflow. Runtime processing will load only human-approved configuration and will not require a live AI service.

## 2. Engineering Workstreams

### 2.1 Repository and Environment

Establish the approved project structure and execution conventions.

Deliverables:

- Python package and test directories
- Configuration directories
- Fixture directories
- Output directories
- Dependency declaration
- Setup instructions

### 2.2 AI-Assisted Source Onboarding

Implement the workflow that generates, validates and preserves source-to-target mapping proposals.

Deliverables:

- Structured AI proposal format
- Deterministic structural mapping validation
- Human approval, rejection or modification record
- Approved runtime mapping configuration
- Separation of proposed and approved configuration
- Actual AI use and engineering improvement evidence

Runtime trade processing must never consume unapproved mappings.

### 2.3 Deterministic Data Processing

Implement reusable processing components operating from approved source configuration and business rules.

Deliverables:

- Source A and Source B adapters
- Mapping configuration loader
- Canonical transformation
- Numeric and currency conversion
- Decimal trade-value calculation
- Data-quality engine
- Duplicate and identifier engine
- Disposition engine
- Reconciliation engine
- Consumption engine
- Pipeline execution runner

### 2.4 Quality Engineering

Add incremental component testing throughout implementation.

Deliverables:

- Unit tests
- Fixture tests
- Reconciliation tests
- Currency and Decimal tests
- Duplicate and identifier tests
- Pipeline failure tests
- Consumption tests
- End-to-end integration test

Independent final product verification is assigned to the subsequent Quality Engineering Package.

## 3. Implementation Task Register

| ID | Task | Objective | Related Requirements | Design Reference | Dependencies | Expected Output | Completion Criteria | Verification | Priority | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| IP-01 | Establish repository structure | Create the implementation layout and dependency baseline | NFR-1 to NFR-7 | Architecture and Engineering Quality | None | Source, test, fixture, configuration and output directories | Structure is documented and executable | File review and environment check | High | Completed |
| IP-02 | Add baseline fixtures | Preserve supplied Source A and Source B records unchanged | SD-012, fixture design | Synthetic Test Data Design | IP-01 | Baseline CSV fixtures | Baseline records match supplied source values | Independent fixture review | High | Completed |
| IP-03 | Create extended fixtures | Produce representative 15–20-record-per-source test sets | SD-013, SD-014, DQR-1 to DQR-27 | Synthetic Test Data Design | IP-01, approved financial semantics | Extended CSV fixtures and manifest | Every scenario has purpose, source reference and independent expected outcome | Manifest and fixture review | High | Completed |
| IP-04 | Define canonical schema configuration | Declare canonical fields, types and output contract | DR-1 to DR-24 | Canonical Data Model | IP-01 | Schema configuration | All canonical fields and requiredness rules are explicit | Schema validation tests | High | Completed |
| IP-05 | Implement Source A adapter | Read and normalize the Source A record shape | FR-1, FR-3, MTR-1 to MTR-6 | Source-to-Target Mappings | IP-01 | Source A adapter | Supplied and malformed records are handled deterministically | Adapter unit tests | High | Completed |
| IP-06 | Implement Source B adapter | Read and normalize the Source B record shape | FR-2, FR-4, MTR-7 to MTR-12 | Source-to-Target Mappings | IP-01 | Source B adapter | Supplied and malformed records are handled deterministically | Adapter unit tests | High | Completed |
| IP-07 | Implement mapping configuration loader | Load and validate approved source mappings | FR-5, FR-17 | Source-to-Target Mappings | IP-04 | Mapping loader and validation | Missing, duplicate or incompatible mappings fail clearly | Configuration tests | High | Completed |
| IP-08 | Implement AI proposal workflow | Generate, validate and preserve source-mapping proposals | FR-18, FR-19, AIGR-1 to AIGR-15 | AI Engineering and Governance | IP-04, IP-07 | Proposed mappings and evidence record | Proposed mappings are validated and never enter runtime automatically | Workflow tests and human review | High | Completed |
| IP-09 | Review and approve runtime mappings | Obtain human review for AI and mapping recommendations | AIGR-7 to AIGR-12 | AI Engineering and Governance | IP-08 | Approved runtime mapping configuration | Human decisions are traceable to proposals | Manual review and approval record | High | Completed — approved 2026-12-09 |
| IP-10 | Implement canonical transformation | Map approved source records into candidate canonical records | FR-6 to FR-9 | Canonical Model and Mappings | IP-05 to IP-09 | Canonical transformation module | Mapping and source lineage are preserved | Mapping unit tests | High | Completed |
| IP-11 | Implement Decimal conversion | Convert quantity and price safely and calculate trade value after approval | FR-7, FR-10, DR-13 to DR-21 | Canonical Model | IP-10 | Decimal conversion and trade-value component | Non-numeric values are findings; approved calculations are exact | Decimal and boundary tests | High | Completed — boundary outcomes pending |
| IP-12 | Implement currency handling | Trim, uppercase and validate currency codes | DR-17, DQR-8 | Transformation and Data Quality | IP-10 | Currency normalizer and validator | Approved currency transformations are deterministic | Currency fixture tests | High | Completed — supported-currency reference pending |
| IP-13 | Implement completeness and validity checks | Detect missing, invalid and non-finite values | DQR-1 to DQR-14 | Data Quality | IP-10 to IP-12 | Quality findings and correction candidates | No missing or invalid value is silently imputed | Quality unit tests | High | Completed |
| IP-14 | Implement duplicate and identifier handling | Apply composite-key duplicate and conflict rules | DQR-15 to DQR-19 | Transformation and Data Quality | IP-10 | Duplicate and identity engine | Exact duplicates, conflicts and cross-source collisions are distinguished | Duplicate fixture tests | High | Completed |
| IP-15 | Implement approved corrections | Apply deterministic correction rules and revalidation | DQR-12 to DQR-13 | Transformation and Data Quality | IP-12, IP-13 | Correction events and revalidated records | Original values and correction rules remain traceable | Correction tests | High | Completed — correction implementation narrow |
| IP-16 | Implement disposition engine | Assign Published, Quarantined or Excluded once per input record | DQR-14, SD-015 | Reconciliation and Exceptions | IP-13 to IP-15 | Final disposition records | Every record has exactly one final disposition | Disposition tests | High | Completed — record-boundary outcomes pending |
| IP-17 | Implement reconciliation and exception reporting | Account for all inputs and report quality findings | DQR-20 to DQR-27 | Reconciliation and Exceptions | IP-16 | Exception data and execution summary | Published + Quarantined + Excluded equals total input | Reconciliation tests | High | Completed |
| IP-18 | Implement canonical publication | Publish accepted canonical trades | FR-13, DR-22 to DR-24 | Canonical Model | IP-16 | Canonical Trade CSV or equivalent output | Output schema and source lineage are valid | Output contract tests | High | Completed |
| IP-19 | Implement consumption output | Publish traded value by book and currency with trade count | FR-16, DR-25 to DR-26 | Consumption Design | IP-18 | Currency-safe consumption output | No monetary values cross currency groups | Independently calculated aggregation tests | High | Completed |
| IP-20 | Integrate end-to-end pipeline | Connect ingestion through publication and consumption | Architecture | Architecture and Processing Sequence | IP-05 to IP-19 | Reproducible pipeline runner | A baseline or fixture run completes and reconciles | End-to-end integration test | High | Completed |
| IP-21 | Complete pytest suite | Cover components, boundaries and integration | FR-20, NFR-8 to NFR-10 | Engineering Quality | IP-03 and implemented components | Automated test suite | Relevant scenarios execute and evidence is captured | `pytest` execution | High | Completed — 28 tests passed |
| IP-22 | Complete product documentation | Explain setup, use, architecture, assumptions and limitations | FR-21, NFR-14 | Engineering Quality | IP-20, IP-21 | Updated README and supporting docs | Commands and documented behavior reproduce execution | Clean setup validation | High | Completed |
| IP-23 | Capture implementation evidence | Preserve test, reconciliation and AI outputs | AIGR-5, AIGR-8 to AIGR-15 | AI and Engineering Quality | IP-20 to IP-22 | Evidence and limitations summary | Evidence is actual and traceable | Review outputs and test logs | Medium | Completed — AI evidence limitation recorded |

## 4. Dependencies and Execution Sequence

```text
IP-01 Repository
  -> IP-02 Baseline fixtures
  -> IP-03 Extended fixtures
  -> IP-04 Canonical schema
  -> IP-05 and IP-06 Source adapters
  -> IP-07 Mapping loader
  -> IP-08 AI proposal workflow
  -> IP-09 Human-approved mappings
  -> IP-10 Canonical transformation
  -> IP-11 Decimal and trade value
  -> IP-12 Currency handling
  -> IP-13 Completeness and validity
  -> IP-14 Duplicate and identifier handling
  -> IP-15 Corrections and revalidation
  -> IP-16 Disposition
  -> IP-17 Reconciliation and exceptions
  -> IP-18 Canonical publication
  -> IP-19 Consumption
  -> IP-20 End-to-end integration
  -> IP-21 Test suite
  -> IP-22 Product documentation
  -> IP-23 Implementation evidence
```

### Independent Work

Before the mapping approval checkpoint, IP-02, IP-03 and IP-04 may proceed without blocking one another after IP-01.

IP-21 incremental tests should be implemented alongside IP-05 to IP-20 rather than delayed until all implementation is complete.

## 5. Implementation Milestones

| Milestone | Included Tasks | Working Capability | Required Validation | Human Review |
|---|---|---|---|---|
| M1 — Repository and fixture baseline | IP-01 to IP-04 | Project structure, canonical schema and independent fixture manifest | Unmodified baseline and traceable fixture set | Engineering review |
| M2 — Ingestion and mapping | IP-05 to IP-09 | Both sources ingest and map through approved configuration | Mapping, source lineage and governance tests | Mapping approval |
| M3 — Transformation and quality | IP-10 to IP-16 | Canonical records, findings, corrections and dispositions | Decimal, currency, quality and duplicate tests | Data-quality review |
| M4 — Publication and reconciliation | IP-17 to IP-20 | Canonical output, exceptions, reconciliation and consumption | End-to-end run and independent aggregation checks | Product review |
| M5 — Validation and documentation | IP-21 to IP-23 | Reproducible tests and complete product evidence | Clean setup and test execution | Final implementation review |

## 6. Synthetic Fixture Execution Tasks

Fixture creation begins only during Package 4.

The implementation plan requires:

- Original baseline records preserved unchanged.
- Approximately 15–20 records per source in extended fixtures, adjusted only to avoid redundant scenarios.
- Traceable scenario IDs.
- Independent expected outcomes.
- An independent fixture manifest.
- No pipeline dependence on manifest values.

Scenario groups include valid, missing, empty, whitespace-only, exact duplicate, conflicting duplicate, cross-source collision, missing identifier, identifier whitespace, identifier case, financial boundaries, invalid numeric values, currency variations and multiple-issue records.

## 7. Human Approval Checkpoints

Human approval is required for:

- Authority to enter Package 4 implementation execution.
- Approved source-to-target mapping configuration.
- Quantity and price validity outcomes.
- Financial precision and rounding.
- Negative, zero and fractional quantity or price outcomes.
- Currency supported-reference behavior.
- Trade-value calculation and serialization.
- Exception report fields and reconciliation category details.
- AI tool and evidence method.
- Additional dependencies or infrastructure.
- Material architecture deviations.

Routine implementation operations inside an explicitly authorized task do not require approval per task.

## 8. Outstanding Risks and Blockers

| Risk or Blocker | Impact | Treatment |
|---|---|---|
| Financial boundary rules unresolved | Fixture expectations and validation behavior may change | Defer expected outcomes until approved |
| Precision and rounding unresolved | Trade value and serialization could change | Use Decimal internally; no premature rounding |
| Currency reference unresolved | Unsupported-currency behavior cannot be finalized | Use an approved documented reference before validation |
| Reconciliation format unresolved | Exception implementation detail may change | Define only after the canonical dispositions are approved |
| AI tool unresolved | Engineering evidence method cannot be finalized | Select and document before AI workflow implementation |
| Approved mapping configuration pending | Runtime mapping cannot be finalized | Use proposal-only mode until human approval |

## 9. Expected Repository Changes

```text
trade-data-product/
├── src/ or trade_data_product/
├── tests/
├── fixtures/
│   ├── baseline/
│   ├── extended/
│   └── manifest.json or manifest.md
├── config/
│   ├── proposed/
│   └── approved/
├── output/
├── README.md
└── Implementation Plan/
    └── implementation_plan.md
```

The exact package layout must be finalized during implementation execution without introducing new architecture.

## 10. Definition of Implementation Completion

Implementation is complete when:

- Both source adapters execute end-to-end.
- Approved mappings produce canonical records.
- Canonical data, findings and dispositions are traceable.
- Reconciliation accounts for every input record.
- Canonical publication and currency-safe consumption work reproducibly.
- `pytest` results and setup instructions are accurate.
- AI proposals and human approvals remain separate and traceable.
- No unapproved rule or dependency is introduced.
- Outstanding implementation limitations are documented.

## 11. Next Package Boundary

Package 3 completes with an approved implementation plan and an authorized implementation scope.

Package 4 — Implementation Execution will begin only after explicit authorization. It will then create synthetic fixtures, code, tests and product outputs.
