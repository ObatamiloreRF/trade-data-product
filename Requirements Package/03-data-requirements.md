# Data Requirements

## Canonical Model

| Attribute | Source A | Source B | Data Type | Required | Description |
|---|---|---|---|---|---|
| `trade_id` | `Trade_ID` | `Transaction_Ref` | String | Yes | Source-local trade identifier |
| `source_system` | Constant: Source A | Constant: Source B | String | Yes | Originating source system |
| `book` | `Book` | `Portfolio` | String | Yes | Business book or portfolio identifier |
| `instrument` | `Instrument` | `Security` | String | Yes | Traded instrument or security identifier |
| `quantity` | `Quantity` | `Units` | Decimal or approved numeric representation | Yes | Quantity or units traded |
| `price` | `Price` | `Trade_Price` | Decimal or approved numeric representation | Yes | Trade price |
| `currency` | `Currency` | `CCY` | String | Yes | Trade currency code |
| `trade_value` | Calculated | Calculated | Decimal or approved numeric representation | Yes for accepted trades | Calculated trade value |

## Data Requirements Register

| ID | Category | Requirement | Authoritative Source | Origin Classification | Priority | Acceptance Criteria Reference | Approval Status |
|---|---|---|---|---|---|---|---|
| DR-1 | Canonical Model | One canonical record must represent one source trade record at the supplied source-record granularity. | `assessment.md` — canonical trade model | Explicit granularity / Derived | High | AC-3, AC-9 | Proposed |
| DR-2 | Canonical Identifier | `trade_id` must preserve the source-provided trade identifier without inventing or replacing it. | `assessment.md` — canonical model | Derived | High | AC-3 | Proposed |
| DR-3 | Canonical Provenance | `source_system` must identify the originating source as Source A or Source B. | `assessment.md` — canonical model | Explicit | High | AC-3 | Proposed |
| DR-4 | Canonical Text | `book` must map from Source A `Book` or Source B `Portfolio`. | `assessment.md` — schemas and canonical model | Explicit | High | AC-3 | Proposed |
| DR-5 | Canonical Text | `instrument` must map from Source A `Instrument` or Source B `Security`. | `assessment.md` — schemas and canonical model | Explicit | High | AC-3 | Proposed |
| DR-6 | Canonical Quantity | `quantity` must map from Source A `Quantity` or Source B `Units`. | `assessment.md` — schemas and canonical model | Explicit | High | AC-3, AC-4 | Proposed |
| DR-7 | Canonical Price | `price` must map from Source A `Price` or Source B `Trade_Price`. | `assessment.md` — schemas and canonical model | Explicit | High | AC-3, AC-4 | Proposed |
| DR-8 | Canonical Currency | `currency` must map from Source A `Currency` or Source B `CCY`. | `assessment.md` — schemas and canonical model | Explicit | High | AC-3, AC-4 | Proposed |
| DR-9 | Schema Standardization | Canonical field names must use consistent lowercase attribute names. | `assessment.md` — standardize field names | Explicit | High | AC-3 | Proposed |
| DR-10 | Schema Standardization | Schema standardization must not alter the meaning of source identifiers, books, instruments, quantities, prices, or currencies. | Human-directed constraint | Human-directed / Proposed | High | AC-3, AC-10 | Proposed |
| DR-11 | Text Standardization | Safe whitespace handling for text fields requires an approved deterministic rule. | Human-directed refinement | Proposed enhancement | Low | AC-4 | Requires human approval |
| DR-12 | Identifier Standardization | Instrument, book, and source trade identifiers must not be case-folded, trimmed, padded, or otherwise reformatted without an approved data rule. | Human-directed control | Human-directed | High | AC-3, AC-10 | Proposed |
| DR-13 | Numeric Data | Quantity and price values must be represented as numeric values for accepted records. | `assessment.md` — standardize data types | Explicit | High | AC-4 | Proposed |
| DR-14 | Numeric Data | Financially sensitive calculations must use an approved numeric representation that avoids uncontrolled binary floating-point behavior. | Human-directed best-practice refinement | Proposed enhancement | Medium | AC-7 | Requires human approval |
| DR-15 | Numeric Data | Invalid data types must be detected rather than silently converted or coerced. | `assessment.md` — handle invalid values | Derived | High | AC-5 | Proposed |
| DR-16 | Numeric Precision | Precision and rounding rules for quantity, price, and trade value remain unresolved pending business approval. | Human-directed boundary clarification | Unapproved decision | Medium | AC-7 | Requires human approval |
| DR-17 | Currency Data | Currency normalization, including uppercase conversion and whitespace handling, requires an approved rule. | Human-directed refinement | Proposed enhancement | Low | AC-4 | Requires human approval |
| DR-18 | Financial Calculation | `trade_value` must be quantity multiplied by price for accepted records if this derived business rule is approved. | `assessment.md` — canonical trade value attribute | Derived | High | AC-7 | Requires human approval |
| DR-19 | Financial Calculation | Calculated trade value must remain traceable to the quantity and price used in the calculation. | Human-directed control | Proposed enhancement | Medium | AC-7 | Requires human approval |
| DR-20 | Financial Boundary | Rules for negative, zero, or fractional quantities require human approval. | Human-directed ambiguity resolution | Unapproved decision | Medium | AC-5, AC-7 | Requires human approval |
| DR-21 | Financial Boundary | Rules for negative, zero, or fractional prices require human approval. | Human-directed ambiguity resolution | Unapproved decision | Medium | AC-5, AC-7 | Requires human approval |
| DR-22 | Output Contract | The consolidated output must contain one row or equivalent record per included source trade and preserve source provenance. | `assessment.md` — Part A and canonical model | Explicit / Derived | High | AC-9 | Proposed |
| DR-23 | Output Contract | The consolidated output must include the canonical attributes `trade_id`, `source_system`, `book`, `instrument`, `quantity`, `price`, `currency`, and `trade_value` where applicable to accepted records. | `assessment.md` — Part B | Explicit | High | AC-3, AC-9 | Proposed |
| DR-24 | Output Contract | The output format must be documented and reusable for a consumer example or downstream query. | `assessment.md` — publish reusable output | Explicit | High | AC-9 | Proposed |
| DR-25 | Consumption | Monetary trade values must not be aggregated across currencies unless an approved foreign-exchange methodology and exchange-rate data exist. | Human-directed financial control | Human-directed / Proposed | High | AC-8 | Requires human approval |
| DR-26 | Consumption | A consumption example may aggregate quantity by currency or trade value within a book and currency grouping. | `assessment.md` — consumption example; human-directed currency control | Proposed enhancement | Medium | AC-8 | Proposed; grouping rule requires approval |

## Granularity

- Canonical granularity is one source trade record.
- Duplicate and identifier relationships must be resolved through approved record disposition rules, not assumed global uniqueness.

## Data Types

- Text fields must retain source meaning until an approved cleansing rule is applied.
- Numeric fields must use an approved representation capable of deterministic financial validation and calculation.
- Final precision, rounding, and negative/zero/fractional policies are pending human decisions.

## Financial Calculations

- The proposed derived formula is `trade_value = quantity * price`.
- Cross-currency aggregation is not permitted by an unstated conversion assumption.
- No FX conversion, imputation, or invented financial value is authorized by this requirements package.

## Output Data Contract

- The exact file, table, or query format is not selected in Package 1.
- The output contract must remain inspectable and reusable in accordance with the canonical model.
