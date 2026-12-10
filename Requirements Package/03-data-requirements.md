# Data Requirements

## Canonical Model

| Attribute | Source A | Source B | Data Type | Required | Description |
|---|---|---|---|---|---|
| `trade_id` | `Trade_ID` | `Transaction_Ref` | String | Yes | Source-local trade identifier |
| `source_system` | Assigned | Assigned | String | Yes | Originating source system |
| `book` | `Book` | `Portfolio` | String | Yes | Trading book or portfolio |
| `instrument` | `Instrument` | `Security` | String | Yes | Traded instrument or security |
| `quantity` | `Quantity` | `Units` | Decimal | Yes | Quantity traded |
| `price` | `Price` | `Trade_Price` | Decimal | Yes | Executed trade price |
| `currency` | `Currency` | `CCY` | String | Yes | Currency code |
| `trade_value` | Derived | Derived | Decimal | Yes for published trades | Approved quantity multiplied by price |

## Granularity

- One canonical record represents one accepted source trade row.
- The canonical uniqueness key is `(source_system, trade_id)`.
- Source lineage remains preserved.
- Quality metadata remains separate from the canonical trade record where practical.

## Data Types

- Text identifiers and names remain strings unless an approved rule changes them.
- Quantity and price use exact decimal representations.
- Currency is stored as a normalized string.
- Missing values are not silently replaced or inferred.

## Financial Calculations

- Proposed calculation: `trade_value = quantity * price`.
- Precision and rounding require human approval.
- Negative, zero and fractional quantity or price outcomes require explicit business rules.
- No cross-currency monetary aggregation is permitted without approved FX data and methodology.

## Output Data Contract

Published output attributes:

```text
trade_id,source_system,book,instrument,quantity,price,currency,trade_value
```

The exact physical serialization and scale are implementation decisions to be approved in the solution design and implementation process.

## Data Requirements Register

| ID | Category | Requirement | Origin Classification | Priority | Approval Status |
|---|---|---|---|---|---|
| DR-1 | Granularity | Each published canonical record must represent one accepted source trade row. | Product requirement | High | Proposed |
| DR-2 | Identifier | `trade_id` must preserve the source-provided value. | Product requirement | High | Proposed |
| DR-3 | Provenance | `source_system` must identify the originating source. | Product requirement | High | Proposed |
| DR-4 | Text | `book` maps from the source book or portfolio field. | Product requirement | High | Proposed |
| DR-5 | Text | `instrument` maps from the source instrument or security field. | Product requirement | High | Proposed |
| DR-6 | Numeric | `quantity` maps from quantity or units and uses approved decimal handling. | Product requirement | High | Proposed |
| DR-7 | Numeric | `price` maps from price or trade price and uses approved decimal handling. | Product requirement | High | Proposed |
| DR-8 | Currency | `currency` maps from the source currency field. | Product requirement | High | Proposed |
| DR-9 | Standardization | Canonical field names use consistent lowercase names. | Product requirement | High | Proposed |
| DR-10 | Integrity | Schema standardization must not change source business meaning. | Human-directed constraint | High | Proposed |
| DR-11 | Cleansing | Text whitespace and formatting changes require approved deterministic rules. | Product requirement | Low | Requires human approval |
| DR-12 | Identifier | Identifier case and meaning must not change without approval. | Human-directed constraint | High | Proposed |
| DR-13 | Numeric | Accepted quantity and price values must be numeric. | Product requirement | High | Proposed |
| DR-14 | Precision | Financial calculations must use exact decimal arithmetic and approved precision rules. | Product requirement | High | Requires human approval |
| DR-15 | Validity | Invalid numeric types must be detected rather than silently coerced. | Product requirement | High | Proposed |
| DR-16 | Precision | Quantity, price and trade-value rounding require approved policies. | Product requirement | Medium | Requires human approval |
| DR-17 | Currency | Currency trim, uppercase and validation rules require approval. | Product requirement | Medium | Requires human approval |
| DR-18 | Financial Calculation | Trade value is quantity multiplied by price after approval. | Derived product requirement | High | Requires human approval |
| DR-19 | Traceability | Calculated trade value must remain traceable to source quantity and price. | Product requirement | Medium | Proposed |
| DR-20 | Boundary | Negative, zero and fractional quantity rules require human approval. | Financial business decision | Medium | Requires human approval |
| DR-21 | Boundary | Negative, zero and fractional price rules require human approval. | Financial business decision | Medium | Requires human approval |
| DR-22 | Output | Consolidated output preserves source lineage and canonical granularity. | Product requirement | High | Proposed |
| DR-23 | Output | Consolidated output includes canonical fields for published trades. | Product requirement | High | Proposed |
| DR-24 | Consumption | Output format must support a reusable consumer example or query. | Product requirement | High | Proposed |
| DR-25 | Currency | Monetary values must not be aggregated across currencies without approved FX methodology. | Financial control | High | Requires human approval |
| DR-26 | Consumption | Consumption may aggregate trade value within approved book and currency dimensions. | Product enhancement | Medium | Proposed |
