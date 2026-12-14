# Engineering Quality and Operations

## Scope

Define implementation-quality, testing, reproducibility, operational entry points and error handling.

## Proposed Modules

- Source registry and configuration loading
- Profiling and compatibility utilities
- Mapping and canonical transformation
- Decimal and trade-value processing
- Currency validation
- Data-quality and duplicate engines
- Disposition and reconciliation
- Candidate staging and snapshot publication
- Consumption generation
- Execution runner
- AI proposal, validation and approval utilities

Prefer functions and concise modules rather than unnecessary classes or services.

## Operational Entry Points

Design contracts, not implemented commands:

- Recurring processing: process the complete approved source collection
- Independent profiling: profile one source without processing or modifying it
- Configuration validation: validate a candidate source configuration
- Trial processing: process candidate source data in isolation
- Source registration: register only an approved, fingerprint-matched configuration
- Output inspection: inspect active canonical, quality, reconciliation and consumption outputs

The README will document actual commands after implementation establishes their behavior.

## Reproducibility

- Identical inputs and approved rules produce equivalent canonical and consumption outputs.
- Snapshot identity and source file fingerprints establish execution context.
- No candidate output activates until reconciliation and validation succeed.
- Error evidence identifies stage and actionable cause.

## Reproducible Reviewer Operational States

The product must support two isolated operational states using the same reusable application and processing engine.

### Clean Operational Baseline

The clean state contains:

- Sources A and B available and approved.
- Only Sources A and B registered for recurring processing.
- Workflow A executable against the clean baseline.
- Workflow B available for onboarding a separate unfamiliar source.
- Independent baseline evidence and clean reference datasets preserved.

A reviewer must be able to initialize this state through documented instructions. Initialization must not modify original reference datasets or delete existing evidence.

### Completed Demonstration State

The completed state may additionally preserve:

- Completed Workflow B AI recommendations.
- Human clarifications and final decisions.
- Validated configuration fingerprints and approval evidence.
- Source registration evidence.
- Subsequent Workflow A execution results.
- Independent Quality Engineering evidence.

These artifacts are evidence and do not automatically alter source registration. Reproducing Workflow B from the clean baseline must use clean operational registration and isolated evidence, without deleting completed evidence or manually reversing configuration changes.

The exact workspace isolation, initialization and replay mechanism is deferred to Implementation Planning. It must not require separate processing applications or duplicate pipelines.

## Repository and Data Organization

Material areas should distinguish:

- Original business reference artifacts
- Original reference datasets
- Development lifecycle documentation
- Operational input datasets
- Unfamiliar onboarding datasets
- Proposed source configurations
- Approved source configurations
- Reusable source code
- Operational AI instructions
- Automated tests and fixtures
- Candidate and active outputs
- AI interaction evidence
- Human approval evidence
- Quality Engineering evidence

The original datasets must remain unchanged. Proposed configurations must not be discoverable as active operational rules. Evidence artifacts must not activate sources.

## Test Strategy

Use `pytest` and independent expected outcomes for:

- Source registry and configuration validation
- Canonical model and units mapping
- Mapping authority and runtime consumption
- Profiling and structural compatibility
- Exact numeric parsing and multiplication
- Financial boundaries
- Currency normalization and support
- Missing and invalid values
- Exact and normalized duplicates
- Identifier conflicts and invalid group members
- Cross-source identifier preservation
- Row-level reconciliation
- Financial reconciliation
- Candidate serialization reconciliation
- Consumption signed and gross values
- Snapshot success and replacement
- Publication failure protection
- AI proposal isolation
- Approval fingerprint verification
- Generic unfamiliar-source onboarding
- Existing source regression

## Approved Baseline Verification

The supplied baseline remains:

- 20 Source A records
- 20 Source B records
- 40 total input records
- 32 published
- 7 quarantined
- 1 excluded
- 0 unaccounted

Baseline consumption expectations and quarantined/excluded records remain in the approved Requirements Package and must be independently verified.

## Error Handling

- Missing or unreadable required source: source-level/pipeline-level failure.
- Missing required structure: source compatibility failure.
- Invalid or unapproved configuration: pipeline-level failure before mapping use.
- Malformed individual record: record-level quality findings unless a source-level rule requires termination.
- Numeric unsupported condition: quality finding or pipeline failure according to its stage and approved rule.
- Reconciliation failure: no snapshot activation.
- Publication failure: preserve the previous snapshot.

## Product Usability

The completed product should require no knowledge of the original development packages. Setup, Workflow A execution, Workflow B initiation, review and output inspection must be documented from the repository itself.

## Documentation Boundary

The README is implementation documentation and belongs in later authorized work. Solution Design defines interfaces and usability requirements, not implemented commands or actual runtime evidence.

## Requirements Mapping

| Requirements | Design coverage |
|---|---|
| FR-20 to FR-23, FR-24 to FR-28 | Execution, profiling and error handling |
| NFR-1 to NFR-19 | Modularity, reproducibility, portability and snapshot safety |
| PAC-12 to PAC-26 | Testability and acceptance coverage |

## Single-Writer Operating Assumption

The local prototype adopts a lightweight single-writer operating assumption:

- Only one state-changing publication or registration operation may execute against the same operational workspace at a time.
- Readers may consume the active snapshot through the active manifest without becoming state-changing writers.
- No distributed locking, concurrent-writer service or automated recovery platform is required.

This assumption limits concurrent or interrupted state-changing operations. It is not a distributed transaction guarantee or concurrent-writer safety claim. State-changing tools should document whether another operation is active and avoid continuing if the previous state is uncertain.

Implementation details for lightweight coordination and candidate cleanup are deferred to Implementation Planning.
