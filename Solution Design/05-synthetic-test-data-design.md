# Synthetic Test Data Design

## Scope

Define generic implementation and verification fixture strategies. No fixtures are created by this Solution Design activity.

## Baseline Reference Data

The supplied approved baseline contains:

- Source A: 20 input records
- Source B: 20 input records
- Total: 40 input records
- Expected Published: 32
- Expected Quarantined: 7
- Expected Excluded: 1
- Expected Unaccounted: 0

Baseline expected consumption and dispositions are defined in the approved Requirements Package and remain independent of implementation behavior.

The original reference datasets must remain unchanged and must not be overwritten by operational or demonstration data.

## Fixture Categories

| Category | Purpose |
|---|---|
| Original reference data | Business requirements and independent final baseline evidence |
| Implementation fixtures | Small deterministic component examples |
| Component fixtures | Mapping, parsing, quality, duplicate and reconciliation boundaries |
| Integration fixtures | Full pipeline behavior and source regression |
| Independent acceptance fixtures | Quality Engineering verification and final unfamiliar-source acceptance |

## Generic Verification Scenarios

- Source ingestion and source provenance
- Added and removed unused columns
- Reordered columns
- Missing or renamed required columns
- Recurring source profiling
- Configuration-driven mappings
- Canonical `units` mappings
- Positive, negative, zero and fractional units
- Positive, negative and zero prices
- Missing, invalid and non-finite financial values
- Two-decimal and high-precision financial values
- Exact trade-value multiplication
- Signed and gross aggregation
- Supported and unsupported currencies
- Exact duplicate groups
- Valid normalized equivalent groups
- Conflicting valid records
- Mixed equivalent and conflicting groups
- Invalid repeated identifier members
- Cross-source identifier collisions
- Missing identifiers
- Source-row association
- Quality findings with multiple conditions
- Row-level reconciliation
- Canonical and consumption reconciliation
- Candidate output serialization
- Snapshot replacement
- Failed and interrupted publication
- Orphaned inactive candidate directory cleanup
- Approved and unapproved configuration isolation
- Configuration fingerprint mismatch
- Generic unfamiliar-source onboarding
- Existing A/B source regression

## Duplicate Verification Examples

Fixtures may cover:

- Valid exact duplicate records
- Valid normalized-equivalent records
- Conflicting source-local identifier groups
- Mixed duplicate and conflict groups
- Invalid members within repeated identifier groups
- Cross-source identifier collisions
- Missing identifiers
- High-precision numeric differences

These examples remain generic design verification scenarios, not predefined Source C data.

## Manifest Principles

Any fixture manifest must record:

- Scenario identifier
- Source fixture reference
- Intended issue
- Original source value
- Independently defined expected outcome
- Required disposition
- Requirement identifiers
- Quality rule identifiers
- Whether the scenario is component, integration or acceptance scope

The processing pipeline must not consult a test manifest to determine record behavior.

## Test Isolation

- Synthetic fixtures must not overwrite original reference datasets.
- Fixtures must be traceable and independently expected outcomes must be defined before execution.
- No verification scenario is considered passed solely from successful execution.
- AI onboarding evidence must be separate from deterministic test evidence.

## Source C Deferral

Source C remains an independent, unseen Quality Engineering acceptance dataset. No Source C schema, records, mappings or expected results are established here.
