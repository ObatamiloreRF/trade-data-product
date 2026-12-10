# Transformation and Data Quality

## Scope

Define deterministic transformation sequencing, completeness and validity checks, correction behavior, duplicate evaluation and quality findings.

## Processing Sequence

1. Read source row and attach `source_system`.
2. Validate source configuration and required source columns.
3. Map source fields to canonical names.
4. Normalize approved text and identifier whitespace.
5. Normalize currency trim and uppercase.
6. Parse quantity and price into `Decimal`.
7. Apply completeness and numeric validity checks.
8. Apply approved correction rules and revalidate.
9. Evaluate canonical consistency and trade-value eligibility.
10. Evaluate exact duplicates and conflicting identifier groups.
11. Assign exactly one final disposition.
12. Emit findings and reconciliation evidence.

## Standardization Rules

- Canonical field names are lower-case and fixed.
- Identifier case is preserved.
- Identifier whitespace is trimmed and logged as a correction.
- Book and instrument values are preserved unless a separately approved rule exists.
- Currency whitespace is removed and currency text is uppercased.
- Null, empty and whitespace-only values remain distinguishable in source metadata.
- Numeric values use `Decimal`.

## Completeness Rules

| Field | Missing Handling |
|---|---|
| `trade_id` | Quarantine; do not generate a replacement |
| `source_system` | Pipeline configuration or source-adapter error |
| `book` | Quarantine or approved deterministic correction |
| `instrument` | Quarantine or approved deterministic correction |
| `quantity` | Quarantine; no financial imputation |
| `price` | Quarantine; no financial imputation |
| `currency` | Quarantine unless an approved deterministic rule resolves it |

## Validity Rules

- Quantity and price must parse successfully as Decimal.
- NaN and infinity representations are invalid.
- Negative quantity may be permitted only under the proposed equity-focused rule.
- Zero quantity is proposed invalid.
- Fractional quantity is proposed permitted.
- Negative price is proposed invalid.
- Zero price is proposed invalid.
- Fractional price is proposed permitted.
- Currency must be valid after normalization against a documented currency reference.
- These financial outcomes require explicit human confirmation before implementation expected results are finalized.

## Identifier and Duplicate Rules

Evaluate duplicates after approved identifier whitespace normalization:

| Scenario | Disposition |
|---|---|
| Exact duplicate within source | Retain one Published record and exclude additional exact copies with traceability |
| Conflicting records sharing `(source_system, trade_id)` | Quarantine the conflicting group; do not arbitrarily select a record |
| Same identifier across different sources | Retain both otherwise valid records |
| Missing identifier | Quarantine |
| Identifier with surrounding whitespace | Trim, log correction, and revalidate the composite key |
| Identifier case difference | Preserve case; do not apply case-insensitive semantics |

Duplicate evaluation uses the canonical composite key `(source_system, trade_id)`, not trade ID alone.

## Correction Rules

A correction is allowed only for a documented deterministic rule. Approved correction candidates include:

- Identifier surrounding-whitespace removal
- Currency surrounding-whitespace removal
- Currency uppercase conversion

Corrections must:

- Preserve the original value
- Log the rule ID and applied change
- Revalidate completeness and validity
- Remain distinguishable from the final disposition

## Consistency Rules

- Candidate record must satisfy canonical field requirements.
- Quantity and price must be numerically valid under approved policy.
- Trade value is eligible only after quantity and price are valid.
- Currency format must be valid after normalization.
- Source provenance must match the source adapter.

## Quality Finding Fields

Each finding should include:

- `finding_id`
- `source_system`
- `source_row`
- `source_trade_id`
- `rule_id`
- `field_name`
- `severity`
- `reason_code`
- `original_value`
- `corrected_value`
- `disposition`

## Requirements Mapping

| Requirement ID | Design Decision | Design Component | Status |
|---|---|---|---|
| FR-6 to FR-8 | Deterministic normalization | Transformation engine | Designed |
| FR-11 | Missing and invalid handling | Completeness and validity engine | Designed |
| FR-12 | Composite key and duplicate behavior | Duplicate engine | Previously approved |
| DQR-1 to DQR-14 | Completeness, validity and correction | Quality engine | Designed |
| DQR-15 to DQR-19 | Duplicate and identifier classification | Duplicate engine | Designed |
| DQR-20 to DQR-23 | Quality findings and traceability | Quality report | Designed |
| PAC-4 to PAC-7 | Numeric and quality validation evidence | Test strategy | Verification pending |
