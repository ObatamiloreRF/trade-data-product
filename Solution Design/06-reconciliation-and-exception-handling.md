# Reconciliation and Exception Handling

## Scope

Define record dispositions, reconciliation, exception reporting, correction traceability and pipeline failure behavior.

## Record Dispositions

Every input record receives exactly one mutually exclusive final disposition:

| Disposition | Meaning |
|---|---|
| Published | Record passes approved validation and appears in canonical output |
| Quarantined | Record requires investigation or is excluded under an approved quarantine rule |
| Excluded | Record is intentionally excluded, such as an exact duplicate copy or approved processing exclusion |

## Reconciliation Formula

```text
Total input records
= Published records
+ Quarantined records
+ Excluded records
```

A successful run must account for every input record exactly once. Quality findings do not add or subtract from reconciliation counts and may affect multiple records or rules.

## Correctable Records

A record may be Published after a deterministic approved correction only when:

- The correction rule is approved
- The original value remains available
- The correction event is logged
- The record passes revalidation
- The final disposition remains mutually exclusive

## Quality Findings

Proposed exception fields:

- `finding_id`
- `source_system`
- `source_row`
- `source_trade_id`
- `rule_id`
- `field_name`
- `reason_code`
- `severity`
- `original_value`
- `corrected_value`
- `final_disposition`

Quality findings remain separate from the core canonical dataset.

## Correction Traceability

Each correction event includes:

- Before value
- After value
- Rule ID
- Correction timestamp or execution ID, if implementation metadata is retained
- Source lineage
- Final disposition

## Duplicate and Exception Traceability

- Exact duplicate copies are Excluded with source row and duplicate representative information.
- Conflicting duplicate groups are Quarantined without arbitrary selection.
- Cross-source collisions remain separate Published records where otherwise valid.
- Missing identifiers are Quarantined and never receive generated replacements.

## Execution Summary

The summary should include:

- Total input records
- Published record count
- Quarantined record count
- Excluded record count
- Finding count
- Correction count
- Reconciliation status
- Pipeline stage status

## Pipeline-Level Failure Handling

Pipeline failures include unreadable files, missing required inputs, invalid configuration or unexpected execution-stage errors. A pipeline failure:

- Identifies the failed stage
- Provides an actionable error
- Does not present a false successful reconciliation
- Does not silently process partial output

## Record-Level Failure Handling

Record-level findings create traceable outcomes but do not inherently stop the pipeline unless a required configuration or system-level constraint fails.

## Requirements Mapping

| Requirement ID | Design Decision | Design Component | Status |
|---|---|---|---|
| FR-14, FR-15 | Exception and reconciliation outputs | Disposition and reconciliation components | Designed |
| DQR-20 to DQR-27 | Traceable findings and reconciliation | Exception report and summary | Designed |
| FR-22, NFR-11 to NFR-13 | Failure separation and clear errors | Execution runner | Designed |
| PAC-5, PAC-6, PAC-14 | Observable reconciliation evidence | pytest and execution summary | Verification pending |
