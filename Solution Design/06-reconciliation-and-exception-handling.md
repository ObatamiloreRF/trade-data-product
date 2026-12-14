# Reconciliation and Exception Handling

## Scope

Define dispositions, quality findings, two reconciliation stages and pipeline failure behavior.

## Final Dispositions

Every input record in a successfully completed run has exactly one mutually exclusive disposition:

| Disposition | Meaning |
|---|---|
| Published | The record passes all publication requirements |
| Quarantined | The record is missing, invalid, conflicting or unresolved |
| Excluded | A redundant valid copy is intentionally omitted under approved duplicate handling |

A record may have multiple findings, but one final disposition.

## Stage 1 — Pre-Publication Record and Financial Reconciliation

Verify:

- Every input record has a source snapshot and source-record identity.
- Every input record has exactly one final disposition.
- Published + Quarantined + Excluded equals total input records.
- No input record is silently lost or unexpectedly introduced.
- Source-record identities remain associated with the correct canonical values.
- Mapped canonical attributes correspond to the source row.
- `trade_value` equals `units * price` for published records.
- Financial precision is preserved.
- Published identities satisfy `(source_system, trade_id)` uniqueness.
- Duplicate exclusions reference valid resolved equivalent groups.
- Conflict groups quarantine every member.
- Invalid identifier-group members remain accountable.

This stage cannot rely only on aggregate counts.

## Stage 2 — Candidate Output Reconciliation

After canonical and consumption candidate outputs are generated and serialized:

- Verify canonical output schema.
- Reassociate each canonical row with its source record.
- Verify exact serialized financial values.
- Verify trade counts in consumption.
- Verify signed traded value sums signed trade values.
- Verify gross traded value sums absolute trade values.
- Verify grouping remains by book and currency.
- Verify no monetary values span currencies.
- Verify candidate canonical and consumption data share the same snapshot identity.
- Verify no candidate output represents a different run.

Both stages must succeed before publication activation.

## Quality Findings

Keep quality findings separate from dispositions. A finding includes:

- Finding ID
- Snapshot ID
- Source identity and file identity
- Source-record ordinal and physical line if both are relevant
- Rule ID
- Field or structural condition
- Reason code
- Original value
- Normalized or corrected value
- Identifier-group association
- Human investigation status
- Final disposition when established

## Correction Traceability

A correction may be used only for an approved deterministic rule. Record:

- Before value
- After value
- Rule ID
- Source-record reference
- Revalidation result
- Final disposition

## Duplicate and Conflict Traceability

- Valid redundant copies include the retained representative and excluded source-row references.
- Conflict groups include every quarantined source record.
- Cross-source collisions remain separate source records.
- Missing identifiers remain quarantined and cannot be invented.
- Invalid group members remain associated with the unresolved identifier group.

## Execution Summary

The summary must identify:

- Run or snapshot identity
- Source identities and file fingerprints
- Input count
- Published, quarantined and excluded counts
- Disposition reconciliation status
- Finding count and correction count
- Candidate canonical and consumption validation status
- Pipeline stage status
- Active or failed publication status

## Pipeline Failure Handling

Pipeline failures include missing or unreadable required sources, missing or invalid configuration, structural incompatibility, transformation failure, reconciliation failure or publication failure. A pipeline failure:

- Identifies the failed stage.
- Preserves the previous successful snapshot.
- Does not present a successful reconciliation.
- Does not activate a partial candidate snapshot.

## Independent Quality Engineering

The reconciliation engine provides runtime controls. Independent Quality Engineering must independently establish expected source rows, dispositions, canonical values and consumption values rather than relying only on self-consistency checks.

## Requirements Mapping

| Requirements | Design coverage |
|---|---|
| BR-5, BR-12 | Traceable record reconciliation and publication integrity |
| FR-14 to FR-15 | Reconciliation and exception outcomes |
| DQR-20 to DQR-27, DQR-33 | Findings, dispositions and record reconciliation |
| PAC-6, PAC-23 | Row-level and complete reconciliation evidence |
