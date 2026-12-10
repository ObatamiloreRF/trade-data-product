# Engineering Quality and Operations

## Scope

Define implementation-quality, testing, reproducibility, setup and documentation expectations.

## Code Organization

Proposed modules:

- Source adapters
- Mapping configuration
- Canonical transformation
- Decimal and trade-value calculation
- Currency validation
- Data-quality and duplicate engines
- Disposition and reconciliation
- Consumption output
- Execution runner
- AI proposal structural validation

## Reproducible Execution

- Approved equivalent inputs and configuration produce equivalent outputs.
- CSV inputs and serialized outputs are deterministic.
- Dependency setup is documented in the implementation README.
- Pipeline stages emit identifiable completion or failure status.

## Setup and Dependencies

Confirmed dependencies:

- Python
- `pytest`
- Python standard-library CSV and JSON support
- A documented currency reference set or ISO 4217 package selected during implementation

Additional dependencies should be avoided unless they materially improve implementation clarity.

## Test Strategy

Use `pytest` for:

- Mapping unit tests
- Canonical model tests
- Decimal conversion tests
- Trade-value calculation tests
- Currency normalization tests
- Missing-value tests
- Duplicate and composite-key tests
- Reconciliation tests
- Consumption tests
- Pipeline error tests
- AI proposal structural validation tests

## Test Coverage

| Area | Required Coverage |
|---|---|
| Source ingestion | Both source schemas and malformed input |
| Mapping | Every source field and derived field |
| Completeness | Null, empty and whitespace-only values |
| Numeric validity | Positive, negative, zero, fractional and non-numeric values |
| Currency | Case, whitespace, missing, invalid and unsupported values |
| Duplicate | Exact, conflicting, missing and cross-source collision |
| Identifier | Whitespace and case behavior |
| Trade value | Approved formula, precision and serialization |
| Reconciliation | Every Published, Quarantined and Excluded category |
| Consumption | Currency-safe book/currency aggregation |
| AI governance | Proposal, validation, approval and runtime separation |
| Execution | Missing file and malformed configuration |

## Error Handling

- Malformed record behavior remains a data-quality outcome unless a pipeline rule requires halt.
- Missing or unreadable input causes pipeline-level failure.
- Invalid approved configuration causes pipeline-level failure.
- Unexpected execution exceptions include stage and actionable error detail.
- Pipeline failures do not present false successful reconciliation.

## Documentation

The implementation README must include:

- Prerequisites
- Setup
- Fixture location
- Execution command
- Output locations
- Test command
- Assumptions
- Known limitations

## Requirements Mapping

| Requirement ID | Design Decision | Design Component | Status |
|---|---|---|---|
| FR-20 to FR-23 | Automated validation and clear execution | pytest suite and runner | Designed |
| NFR-1 to NFR-17 | Maintainability, portability and reproducibility | Module structure and setup | Designed |
| PAC-12 to PAC-14 | Observable test and error evidence | Test suite and execution output | Verification pending |
