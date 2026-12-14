# Data Requirements

## Canonical Model

| Attribute | Source A | Source B | Data Type | Required | Description |
|---|---|---|---|---|---|
| `trade_id` | `Trade_ID` | `Transaction_Ref` | String | Yes | Identifier assigned by the originating source |
| `source_system` | Assigned | Assigned | String | Yes | Identifier of the originating source system |
| `book` | `Book` | `Portfolio` | String | Yes | Business book or portfolio associated with the trade |
| `instrument` | `Instrument` | `Security` | String | Yes | Financial instrument associated with the trade |
| `units` | `Quantity` | `Units` | Exact decimal | Yes | Signed number of units of the instrument traded |
| `price` | `Price` | `Trade_Price` | Exact decimal | Yes | Price per unit in the associated trade currency |
| `currency` | `Currency` | `CCY` | String | Yes | Currency in which the trade price and value are represented |
| `trade_value` | Derived | Derived | Exact decimal | Yes for published trades | Units multiplied by price |

## Granularity and Identity

- Each canonical record represents one accepted source trade row.
- `(source_system, trade_id)` is the approved canonical source-level identity.
- This identity establishes uniqueness within an originating source; it does not establish global economic trade uniqueness.
- Source lineage and original source values remain preserved.
- Quality metadata remains separate from the canonical record where practical.

## Data Types and Precision

- Text identifiers and names remain strings until an approved rule establishes normalization.
- Units and price use precision-preserving financial representations.
- Currency is stored as a normalized uppercase supported-currency code for published records.
- Missing values are not silently replaced or inferred.
- Financial precision is preserved through ingestion, duplicate evaluation, transformation, calculation and publication.
- Distinct financial values must not become equivalent through lossy conversion.
- No intermediate rounding or unapproved publication rounding is permitted.

## Financial Calculations

- Trade value is calculated as `units * price` after approved record validity checks.
- Negative units represent signed trading activity under the equity-oriented prototype policy.
- Zero units are quarantined.
- Negative or zero prices are quarantined.
- Missing, invalid and non-finite units or price values are quarantined.
- Signed traded value is the sum of signed trade values.
- Gross traded value is the sum of absolute trade values.
- Monetary values must not be aggregated across currencies without an approved FX methodology.

## Output Data Contract

Published output attributes:

```text
trade_id,source_system,book,instrument,units,price,currency,trade_value
```

## Source Mapping Semantics

For Source A and Source B only, the following mappings are approved:

- Trade identifier fields map to `trade_id`.
- Book and Portfolio map to `book`.
- Instrument and Security map to `instrument`.
- Quantity and Units map to `units`.
- Price and Trade_Price map to `price`.
- Currency and CCY map to `currency`.

Future source mappings require independent semantic assessment and human approval.

## Data Requirements Register

| ID | Category | Requirement | Origin Classification | Priority | Approval Status |
|---|---|---|---|---|---|
| DR-1 | Granularity | Each published canonical record must represent one accepted source trade row. | Product requirement | High | Approved prototype |
| DR-2 | Identifier | `trade_id` must preserve the source-provided value unless an approved deterministic whitespace rule applies. | Product requirement | High | Approved prototype |
| DR-3 | Provenance | `source_system` must identify the originating source. | Product requirement | High | Approved prototype |
| DR-4 | Text | `book` maps from the source book or portfolio field under the approved Source A and Source B semantic mapping. | Approved mapping | High | Approved prototype |
| DR-5 | Text | `instrument` maps from the source instrument or security field under the approved Source A and Source B semantic mapping. | Approved mapping | High | Approved prototype |
| DR-6 | Numeric | `units` maps from Source A `Quantity` or Source B `Units` and uses approved precision-preserving handling. | Approved mapping | High | Approved prototype |
| DR-7 | Numeric | `price` maps from Source A `Price` or Source B `Trade_Price` and uses approved precision-preserving handling. | Approved mapping | High | Approved prototype |
| DR-8 | Currency | `currency` maps from the source currency field under the approved Source A and Source B semantic mapping. | Approved mapping | High | Approved prototype |
| DR-9 | Standardization | Canonical field names use consistent lowercase snake-case names. | Product requirement | High | Approved prototype |
| DR-10 | Integrity | Schema standardization must not change source business meaning without an approved rule. | Product governance requirement | High | Approved prototype |
| DR-11 | Cleansing | Applicable leading and trailing whitespace must be trimmed according to approved deterministic rules while meaningful internal whitespace is preserved. | Approved standardization policy | Medium | Approved prototype |
| DR-12 | Identifier | Identifier capitalization and meaning must not change without approval. | Approved standardization policy | High | Approved prototype |
| DR-13 | Numeric | Accepted units and price values must be valid exact-decimal values. | Product requirement | High | Approved prototype |
| DR-14 | Precision | Financial calculations must preserve precision and use no intermediate rounding. | Approved financial policy | High | Approved prototype |
| DR-15 | Validity | Invalid numeric types must be identified and retained traceably. | Product requirement | High | Approved prototype |
| DR-16 | Precision | Unapproved publication rounding must not be introduced. | Approved financial policy | High | Approved prototype |
| DR-17 | Currency | Currency values must be trimmed, uppercased and validated against the approved supported-currency reference. | Approved standardization policy | High | Approved prototype |
| DR-18 | Financial Calculation | Trade value is units multiplied by price after approved validity checks. | Approved financial policy | High | Approved prototype |
| DR-19 | Traceability | Calculated trade value must remain traceable to source units and price. | Product requirement | High | Approved prototype |
| DR-20 | Boundary | Positive and negative units are accepted; zero units are quarantined; fractional units are accepted. | Approved financial policy | High | Approved prototype |
| DR-21 | Boundary | Positive prices are accepted; negative or zero prices are quarantined. | Approved financial policy | High | Approved prototype |
| DR-22 | Output | Consolidated output preserves source lineage and canonical granularity. | Product requirement | High | Approved prototype |
| DR-23 | Output | Consolidated output includes all canonical fields for published trades. | Product requirement | High | Approved prototype |
| DR-24 | Consumption | Output format must support a reusable consumer example. | Product requirement | High | Approved prototype |
| DR-25 | Currency | Monetary values must not be aggregated across currencies without an approved FX methodology. | Approved financial policy | High | Approved prototype |
| DR-26 | Consumption | Consumption must provide trade counts, signed traded value and gross traded value within approved book and currency dimensions. | Product requirement | High | Approved prototype |
| DR-27 | Identity | Source-local uniqueness is `(source_system, trade_id)` and does not establish cross-source economic uniqueness. | Approved identity policy | High | Approved prototype |
| DR-28 | Snapshot | Canonical publication represents the current successfully processed full snapshot, not accumulated historical activity. | Approved recurring-processing policy | High | Approved prototype |
