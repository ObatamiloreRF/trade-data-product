# Consumption and Snapshot Publication

## Scope

Define the single authoritative currency-safe consumption contract and manifest-controlled snapshot publication design.

## Consumption Contract

Canonical consumption output:

```text
book,currency,trade_count,signed_traded_value,gross_traded_value
```

Definitions:

- `book`: published canonical book grouping dimension.
- `currency`: published canonical currency grouping dimension.
- `trade_count`: number of published canonical records in the book/currency group.
- `signed_traded_value`: exact sum of signed individual `trade_value` values in the group.
- `gross_traded_value`: exact sum of absolute individual `trade_value` values in the group.

The canonical Trade model retains one record-level `trade_value = units * price` attribute. Consumption derives the two approved monetary measures from published canonical trade values.

## Aggregation Rules

- Group by `book` and `currency` only.
- Use exact Decimal arithmetic.
- Do not apply FX conversion or combine currencies.
- Do not introduce profit and loss, exposure, cash flow or portfolio valuation.
- Deterministic ordering must be established before serialization.

## Consumption Reconciliation

Before publication, reconcile consumption with the candidate canonical output:

- Canonical record membership
- Trade count
- Signed traded-value sum
- Gross traded-value sum
- Currency boundaries
- Snapshot identity
- Deterministic ordering

## Output Serialization

Serialize canonical and consumption decimal values deterministically without binary floating-point conversion. No fixed scale or unapproved rounding policy is introduced. Original source representations remain in lineage evidence.

## Full Snapshot Publication Lifecycle

1. Establish a candidate run identity.
2. Generate candidate canonical and exception outputs in staging.
3. Generate candidate consumption output from candidate canonical records.
4. Complete record and financial reconciliation.
5. Serialize candidate outputs.
6. Reconcile serialized canonical and consumption content.
7. Create a complete candidate snapshot manifest.
8. Atomically activate the manifest only after every check succeeds.
9. Record the newly active snapshot and preserve execution evidence.

The active manifest identifies the currently successful canonical, consumption and exception outputs for the run.

## Snapshot Integrity

- Activated snapshot contents are immutable once activated.
- Candidate canonical, consumption and exception outputs remain isolated until validation succeeds.
- Atomic active-manifest replacement is the publication commit point.
- Consumers resolve the active manifest once per logical read operation and must not combine files from different snapshots.
- Previously activated snapshot files remain available while referenced by readers.
- Any failure before the publication commit point preserves the previous active snapshot.
- Interrupted or abandoned candidate directories remain inactive.
- Orphaned candidate directories may be removed only through controlled cleanup that cannot remove active or required evidence snapshots.

## Publication Safety

- Missing or unreadable required source: no activation.
- Incompatible required structure: no activation.
- Invalid or unapproved configuration: no activation.
- Transformation or financial calculation failure: no activation.
- Record or candidate-output reconciliation failure: no activation.
- Serialization or publication failure: no activation.
- A successful snapshot containing fewer records replaces the previous snapshot without historical accumulation.
- The previous successful snapshot remains active until atomic manifest activation succeeds.

Consumers resolve the active manifest once per logical read operation so canonical and consumption outputs originate from the same snapshot.

## Scope Boundaries

- No FX conversion or cross-currency aggregation.
- No profit, risk, exposure, cash flow or position valuation measures.
- No append, upsert, historical accumulation or trade correction versioning.
- No streaming or automated scheduling requirement.

## Requirements Mapping

| Requirements | Design coverage |
|---|---|
| FR-16, FR-24, FR-28 | Consumption and snapshot processing |
| DR-25 to DR-26 | Currency-safe signed and gross consumption |
| DQR-33 | Candidate reconciliation and snapshot integrity |
| NFR-5, NFR-17 to NFR-19 | Reproducibility and snapshot safety |
| PAC-8, PAC-19, PAC-23, PAC-24 | Consumption and replacement evidence |
