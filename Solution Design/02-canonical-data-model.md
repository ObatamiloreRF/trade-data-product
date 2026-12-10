# Canonical Data Model

## Scope

Define the canonical Trade entity, approved key design, field semantics, nullability, numeric and currency policies, and published serialization contract.

## Canonical Trade Entity

One canonical record represents one source trade record that is eligible for publication.

## Attribute Specification

| Attribute | Type | Required | Definition | Source | Validation |
|---|---|---|---|---|---|
| `trade_id` | String | Yes | Source-local trade identifier, preserved case | Source A `Trade_ID`; Source B `Transaction_Ref` | Non-empty after approved whitespace handling |
| `source_system` | String enum | Yes | Originating source identifier | Assigned `SOURCE_A` or `SOURCE_B` | Must equal an approved source value |
| `book` | String | Yes | Trading book or portfolio identifier | Source A `Book`; Source B `Portfolio` | Non-empty; no case change without approval |
| `instrument` | String | Yes | Security or instrument identifier | Source A `Instrument`; Source B `Security` | Non-empty; preserve source meaning and case |
| `quantity` | Decimal | Yes | Trade quantity or units | Source A `Quantity`; Source B `Units` | Decimal conversion; boundary policy applied |
| `price` | Decimal | Yes | Executed trade price | Source A `Price`; Source B `Trade_Price` | Decimal conversion; boundary policy applied |
| `currency` | String(3) | Yes | ISO-style currency code | Source A `Currency`; Source B `CCY` | Trimmed, uppercased and validated against approved reference |
| `trade_value` | Decimal | Yes | Quantity multiplied by approved price | Derived | Exact Decimal calculation; no premature rounding |

## Granularity

- The canonical output is grain-preserved: one Published record per accepted source trade row.
- Quality metadata is not embedded in the core canonical model.
- Exact duplicates remain one record or none only after approved duplicate disposition.
- Conflicting groups are excluded from Publication and remain Quarantined.
- Cross-source records sharing `trade_id` remain separate.

## Identifier and Key Design

The canonical uniqueness key is:

```text
(source_system, trade_id)
```

Rules:

- Composite-key evaluation occurs after approved identifier whitespace normalization.
- Identifier case is preserved and is not normalized case-insensitively.
- Missing identifiers are Quarantined.
- Replacement identifiers are prohibited.
- Cross-source identical identifiers remain distinct.

## Decimal and Precision Policy

- Quantity and price are converted using `Decimal`.
- Binary floating-point conversion is prohibited for canonical financial calculations.
- The exact formula is `trade_value = quantity * price` for valid accepted records.
- Precision and rounding are not finalized; no intermediate rounding is allowed in the initial design.
- Serialization will define a documented scale and rounding policy before implementation, as a material financial decision.
- Signed trade value and gross traded value are distinct concepts; aggregation must not imply gross value unless quantity and sign behavior are explicitly documented.

## Proposed Equity-Focused Financial Assumptions

These assumptions require explicit human confirmation:

- Negative quantities may represent signed activity.
- Zero quantities are invalid.
- Fractional quantities are permitted.
- Negative prices are invalid.
- Zero prices are invalid.
- Fractional prices are permitted.

A proposed rule must not be applied as an established rule until approved.

## Nullability

- All canonical fields are required for Published records.
- Missing canonical values are represented in quality findings or quarantined records, not invented.
- `trade_value` is null only for a non-published candidate and must never be silently defaulted.

## Operational Quality Metadata

Separate quality metadata will include:

- Source system
- Source row reference
- Original and corrected values
- Quality reason codes
- Correction event
- Final disposition
- Reconciliation identifier

## Output Serialization

Proposed CSV output columns:

```text
trade_id,source_system,book,instrument,quantity,price,currency,trade_value
```

The exact decimal serialization, column order and file naming are implementation-ready design choices to be confirmed during Package 3.

## Requirements Mapping

| Requirement ID | Design Decision | Design Component | Status |
|---|---|---|---|
| BR-2, BR-3 | Canonical attributes and source provenance | Canonical entity | Designed |
| FR-5, FR-9 | Source fields map to canonical model | Mapping contract | Designed |
| FR-10 | Proposed quantity-times-price calculation | Trade-value derivation | Pending final financial approval |
| DR-1 to DR-13 | Canonical granularity and types | Canonical model | Designed |
| DR-14 to DR-21 | Decimal and financial boundary policy | Numeric and financial policy | Proposed; pending confirmation |
| DR-22 to DR-24 | Reusable canonical output contract | Output serializer | Designed |
| DQR-18 to DQR-19 | Composite source-local key | Identifier design | Previously approved direction |
| PAC-3, PAC-4, PAC-7, PAC-9 | Observable canonical mapping, numeric and output evidence | Canonical contract | Verification pending |
