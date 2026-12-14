# Source-to-Target Mapping

## Source A Mapping

| Source Field | Target Field | Approved Transformation | Null or Invalid Value Rule | Quality Rule |
|---|---|---|---|---|
| `Trade_ID` | `trade_id` | Preserve source value; trim leading and trailing whitespace under the approved rule | Missing or whitespace-only value quarantined | Completeness and source-local uniqueness |
| `Book` | `book` | Preserve source meaning and capitalization; trim applicable outer whitespace | Missing or whitespace-only value quarantined | Completeness and consistency |
| `Instrument` | `instrument` | Preserve source meaning and capitalization; trim applicable outer whitespace | Missing or whitespace-only value quarantined | Completeness and consistency |
| `Quantity` | `units` | Preserve precision and signed numeric meaning | Missing, invalid, non-finite or zero units follow approved boundaries | Numeric validity and approved boundaries |
| `Price` | `price` | Preserve precision | Missing, invalid, non-finite, negative or zero price quarantined | Numeric validity and approved boundaries |
| `Currency` | `currency` | Trim outer whitespace and uppercase; validate against `USD`, `CAD`, `GBP`, `EUR` | Missing or unsupported currency quarantined | Currency formatting and support validation |

## Source B Mapping

| Source Field | Target Field | Approved Transformation | Null or Invalid Value Rule | Quality Rule |
|---|---|---|---|---|
| `Transaction_Ref` | `trade_id` | Preserve source value; trim leading and trailing whitespace under the approved rule | Missing or whitespace-only value quarantined | Completeness and source-local uniqueness |
| `Portfolio` | `book` | Preserve source meaning and capitalization; trim applicable outer whitespace | Missing or whitespace-only value quarantined | Completeness and consistency |
| `Security` | `instrument` | Preserve source meaning and capitalization; trim applicable outer whitespace | Missing or whitespace-only value quarantined | Completeness and consistency |
| `Units` | `units` | Preserve precision and signed numeric meaning | Missing, invalid, non-finite or zero units follow approved boundaries | Numeric validity and approved boundaries |
| `Trade_Price` | `price` | Preserve precision | Missing, invalid, non-finite, negative or zero price quarantined | Numeric validity and approved boundaries |
| `CCY` | `currency` | Trim outer whitespace and uppercase; validate against `USD`, `CAD`, `GBP`, `EUR` | Missing or unsupported currency quarantined | Currency formatting and support validation |

## Derived Mappings

| Target Field | Derivation | Approval Status |
|---|---|---|
| `source_system` | Assigned from the approved source adapter and source identity | Approved prototype |
| `trade_value` | `units` multiplied by `price` after validity and precision-preserving processing | Approved prototype |

## Mapping Governance

- Source A and Source B mappings are approved for the supplied sources; future sources require independent semantic approval.
- Meaningful internal whitespace must be preserved.
- Trade identifier and book or instrument capitalization must not change unless separately approved.
- Currency normalization must not infer ambiguous values.
- `US` is not inferred to be `USD`; it is unsupported under the initial prototype currency reference.
- Original source values and approved corrections must remain traceable.
- Detailed cleansing algorithms and implementation mechanisms remain within Solution Design and Implementation Execution.
