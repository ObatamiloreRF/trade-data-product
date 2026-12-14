# Transformation and Data Quality

## Scope

Define reusable Silver-layer transformation, quality validation, identifier-group evaluation and disposition behavior.

## Processing Sequence

1. Load and validate the approved source registry and configuration.
2. Read the source while preserving original values and source-record references.
3. Verify structural compatibility and required columns.
4. Map configured source attributes to canonical attributes.
5. Apply approved outer-whitespace trimming and currency normalization.
6. Preserve original and normalized values separately.
7. Parse `units` and `price` into exact `Decimal` values.
8. Evaluate completeness, numeric validity, financial boundaries and currency support.
9. Preserve invalid members in source-local identifier-group evaluation.
10. Establish identifier groups using `(source_system, normalized_trade_id)`.
11. Identify unresolved conflicts before duplicate exclusion.
12. Quarantine every member of an unresolved conflict group.
13. Evaluate exact or normalized equivalence only within reliably resolved valid groups.
14. Retain one deterministic representative and traceably exclude redundant valid copies.
15. Calculate `trade_value` for eligible records.
16. Assign exactly one final disposition to every input record.

## Structural Integrity

Before processing begins, the product must deterministically detect and reject or quarantine as applicable:

- Duplicate CSV header names.
- Empty or ambiguous CSV headers.
- Malformed CSV record widths that cannot be reliably associated with headers.
- Missing required source columns.
- Invalid JSON configuration structures.
- Duplicate JSON object keys.
- Missing or unreadable required source files.
- Configuration approval fingerprint mismatches or invalid approval evidence references.

Ambiguous structures must not silently influence mappings or publication. Required-source structural failures block the affected source and prevent misleading publication. Individual malformed record widths may be handled as record-level findings only when the source structure remains unambiguous and source-record association is reliable.

## Cleansing and Standardization

Shared rules:

- Trim applicable leading and trailing whitespace.
- Preserve meaningful internal whitespace.
- Preserve identifier, book and instrument capitalization unless a separate approved rule exists.
- Normalize currency to uppercase before supported-currency validation.
- Preserve original values separately from normalized values.
- Do not infer missing identifiers or financial values.
- Do not impute missing mandatory attributes.
- Use approved transformations only; unsupported behavior requires human-governed enhancement.

Source-specific rules may define which approved shared transformations apply, but may not weaken product-level financial or governance rules.

## Financial Validity

| Condition | Disposition |
|---|---|
| Positive units | Valid |
| Negative units | Valid as signed trading activity |
| Fractional units | Valid |
| Zero units | Quarantine |
| Positive price | Valid |
| Negative price | Quarantine |
| Zero price | Quarantine |
| Missing units or price | Quarantine |
| Invalid units or price | Quarantine |
| NaN or infinite units or price | Quarantine |
| Unsupported or missing currency | Quarantine |

`trade_value` is calculated only after units and price pass validity checks:

```text
trade_value = units * price
```

No intermediate rounding or unapproved publication rounding is permitted.

## Decimal Precision

- Parse numeric text using `Decimal`.
- Do not convert through binary floating-point values.
- Set sufficient arithmetic precision for exact operand multiplication and accumulated aggregation.
- Detect inexact operations, overflow and other unsupported numeric conditions.
- Never silently round or truncate.
- Retain original source numeric text separately from canonical numeric values.

## Identifier-Conflict and Duplicate Precedence

Before duplicate exclusion:

1. Preserve every original record.
2. Evaluate validity and financial findings.
3. Build source-local identifier groups after approved identifier normalization.
4. Include every reliably identifiable identifier member, including invalid members.
5. Determine whether the group has conflicting records or cannot reliably establish equivalence.
6. Quarantine every member of an unresolved conflict group.
7. For a resolved valid-equivalence group, retain one deterministic representative.
8. Exclude redundant valid copies traceably.

Failed numeric conversions must never establish duplicate equivalence. Invalid records must not be excluded as valid duplicates. Missing identifiers remain quarantined without invented identifiers. Cross-source identifiers remain separate unless an authoritative economic matching rule is approved.

## Quality Architecture

Use reusable functions or a small rule organization with:

- Stable rule IDs
- Applicability
- Required source fields
- Rule outcome
- Finding reason code
- Original value
- Normalized or corrected value
- Source-record reference
- Final disposition association

A record may produce multiple findings. Finding status, human investigation status, final disposition and execution status remain separate.

## Quality Finding Contract

Each finding should include:

- Finding ID
- Snapshot and source identity
- Source file identity
- Source-record ordinal and physical line when required
- Rule ID
- Field name
- Reason code
- Severity
- Original value
- Normalized or corrected value
- Related identifier group
- Human investigation status
- Final disposition when established

## Final Dispositions

| Disposition | Meaning |
|---|---|
| Published | Valid canonical record passes publication requirements |
| Quarantined | Record cannot safely publish because it is missing, invalid, conflicting or unresolved |
| Excluded | Redundant valid copy is intentionally removed under approved duplicate handling |

Every input in a successfully completed run receives exactly one final disposition.

## Requirements Mapping

| Requirements | Design coverage |
|---|---|
| FR-6 to FR-12, FR-24 to FR-28 | Configuration, normalization, profiling and disposition |
| DR-11 to DR-21 | Cleansing, exact decimals and financial boundaries |
| DQR-1 to DQR-17, DQR-28 to DQR-32 | Completeness, validity, conflicts and duplicate handling |
| PAC-4 to PAC-7, PAC-15 to PAC-18, PAC-26 | Quality and boundary verification |
