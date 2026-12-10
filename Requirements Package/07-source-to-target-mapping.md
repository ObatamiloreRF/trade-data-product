# Source-to-Target Mapping

## Source A Mapping

| Source Field | Target Field | Transformation | Null or Invalid Value Rule | Quality Rule |
|---|---|---|---|---|
| `Trade_ID` | `trade_id` | Preserve source value; apply approved whitespace normalization | Missing or whitespace-only value is quarantined | Completeness and source-local uniqueness |
| `Book` | `book` | Preserve source meaning; no case conversion | Missing or whitespace-only value is quarantined | Completeness and consistency |
| `Instrument` | `instrument` | Preserve source meaning; no case conversion | Missing or whitespace-only value is quarantined | Completeness and consistency |
| `Quantity` | `quantity` | Convert to approved Decimal representation | Invalid or missing value remains traceable; no imputation | Numeric validity and approved boundaries |
| `Price` | `price` | Convert to approved Decimal representation | Invalid or missing value remains traceable; no imputation | Numeric validity and approved boundaries |
| `Currency` | `currency` | Trim whitespace and uppercase; validate against approved reference | Missing or invalid value receives approved disposition | Currency formatting and support validation |

## Source B Mapping

| Source Field | Target Field | Transformation | Null or Invalid Value Rule | Quality Rule |
|---|---|---|---|---|
| `Transaction_Ref` | `trade_id` | Preserve source value; apply approved whitespace normalization | Missing or whitespace-only value is quarantined | Completeness and source-local uniqueness |
| `Portfolio` | `book` | Preserve source meaning; no case conversion | Missing or whitespace-only value is quarantined | Completeness and consistency |
| `Security` | `instrument` | Preserve source meaning; no case conversion | Missing or whitespace-only value is quarantined | Completeness and consistency |
| `Units` | `quantity` | Convert to approved Decimal representation | Invalid or missing value remains traceable; no imputation | Numeric validity and approved boundaries |
| `Trade_Price` | `price` | Convert to approved Decimal representation | Invalid or missing value remains traceable; no imputation | Numeric validity and approved boundaries |
| `CCY` | `currency` | Trim whitespace and uppercase; validate against approved reference | Missing or invalid value receives approved disposition | Currency formatting and support validation |

## Derived Mappings

| Target Field | Derivation | Approval Status |
|---|---|---|
| `source_system` | Set from the source adapter | Approved design direction |
| `trade_value` | Quantity multiplied by price after approved validation and precision rules | Requires human approval |

## Mapping Governance

- Source fields must map only to the documented canonical fields.
- Whitespace removal, currency uppercase conversion, identifier formatting, and other corrections require explicit approved rules.
- Rejected or corrected mappings must remain traceable to their source record.
- Detailed transformation implementation is deferred to Solution Design.
