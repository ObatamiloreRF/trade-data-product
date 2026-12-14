# Canonical Data Model

## Scope

Define the canonical Trade entity, source identity, precision contract and published output representation.

## Canonical Trade Entity

One canonical record represents one accepted source trade row.

| Attribute | Type | Required | Definition | Source or derivation |
|---|---|---|---|---|
| `trade_id` | String | Yes | Identifier assigned by the originating source | Mapped source identifier |
| `source_system` | String | Yes | Approved source identity | Derived from source registry |
| `book` | String | Yes | Business book or portfolio | Approved source mapping |
| `instrument` | String | Yes | Financial instrument | Approved source mapping |
| `units` | Exact decimal | Yes | Signed number of units traded | Source A `Quantity`; Source B `Units` |
| `price` | Exact decimal | Yes | Price per unit in the trade currency | Source A `Price`; Source B `Trade_Price` |
| `currency` | String | Yes | Currency for the trade price and value | Source A `Currency`; Source B `CCY` |
| `trade_value` | Exact decimal | Yes | Units multiplied by price | Derived after validity checks |

The canonical attribute is `units`; `quantity` is not a canonical attribute. Original source columns remain `Quantity` and `Units` respectively.

## Granularity and Identity

- Grain: one accepted source trade row.
- Source-local uniqueness: `(source_system, trade_id)`.
- This key does not establish global economic trade uniqueness.
- Cross-source records remain separate without an approved economic matching rule.
- Missing identifiers are quarantined and never generated.

## Mandatory Attributes

All eight canonical attributes are required for published records. Missing mapped attributes remain quality findings and cannot be inferred or imputed. `source_system` is derived from validated source registration, and `trade_value` is derived only after units and price pass validation.

## Financial Precision

- Parse original numeric text into `Decimal` values without binary floating-point conversion.
- Preserve significant values and exponent information sufficiently for equivalence and calculation.
- No intermediate rounding or unapproved publication rounding.
- `trade_value = units * price` for eligible records.
- Signed and gross traded values remain distinct in consumption.
- Currency values are normalized only through approved trimming and uppercasing.

## Decimal Arithmetic Context

The implementation must determine sufficient arithmetic precision from the operands and required operations rather than applying an arbitrary financial size or scale limit. Multiplication precision and exponent alignment must be checked for exactness. Inexact arithmetic, overflow or unsupported numeric conditions must produce a traceable quality or pipeline failure as appropriate.

## Output Contract

```text
trade_id,source_system,book,instrument,units,price,currency,trade_value
```

Output serialization must be exact decimal text and must not convert values to binary floats. It must not introduce a fixed scale or rounding policy that is not approved. Original source text remains in lineage and evidence structures; canonical serialization is a deterministic representation of the accepted numeric value.

## Operational Metadata

Operational metadata remains separate and includes:

- Source identity and file identity
- Snapshot identity
- CSV ordinal and physical line where both are required
- Original source values
- Normalized values
- Quality findings
- Correction events
- Duplicate-group associations
- Final disposition
- Reconciliation results

## Requirements Mapping

| Requirements | Design coverage |
|---|---|
| DR-1 to DR-28 | Canonical grain, attributes, identity, precision and output |
| FR-5 to FR-10 | Mapping and derived trade-value calculation |
| DQR-1 to DQR-33 | Canonical completeness, validity and reconciliation |
| PAC-9, PAC-15 to PAC-17, PAC-22, PAC-25 | Observable canonical contract and financial evidence |
