# Source-to-Target Mapping

## Mapping Purpose

Source-to-target mappings must preserve source business meaning, define approved standardization, and provide traceability from each canonical attribute to its originating source field.

## Source A Mapping

| ID | Source Field | Target Field | Authoritative Source | Transformation / Rule | Origin Classification | Null or Invalid Value Rule | Quality Rule | Approval Status |
|---|---|---|---|---|---|---|---|---|
| MTR-1 | `Trade_ID` | `trade_id` | `assessment.md` — Source A schema | Preserve the source identifier as a string; no generated or replacement identifier. | Explicit | Missing or malformed values require approved handling. | Completeness and source-local uniqueness checks. | Proposed |
| MTR-2 | `Book` | `book` | `assessment.md` — Source A schema | Map directly to canonical `book`; no meaning-changing cleansing without approval. | Explicit | Missing values require approved handling. | Completeness and consistency checks. | Proposed |
| MTR-3 | `Instrument` | `instrument` | `assessment.md` — Source A schema | Map directly to canonical `instrument`; no case or symbol normalization without approval. | Explicit | Missing values require approved handling. | Completeness and identifier preservation checks. | Proposed |
| MTR-4 | `Quantity` | `quantity` | `assessment.md` — Source A schema | Convert to an approved numeric representation for accepted records. | Explicit in principle / Derived | Invalid or missing values must not be silently corrected. | Numeric validity and approved boundary checks. | Numeric rule requires human approval |
| MTR-5 | `Price` | `price` | `assessment.md` — Source A schema | Convert to an approved numeric representation for accepted records. | Explicit in principle / Derived | Invalid or missing values must not be silently corrected. | Numeric validity and approved boundary checks. | Numeric rule requires human approval |
| MTR-6 | `Currency` | `currency` | `assessment.md` — Source A schema | Preserve the source currency initially; normalization requires an approved rule. | Explicit mapping / Proposed cleansing | Missing or malformed currency values require approved handling. | Currency validity and formatting checks. | Cleansing rule requires human approval |

## Source B Mapping

| ID | Source Field | Target Field | Authoritative Source | Transformation / Rule | Origin Classification | Null or Invalid Value Rule | Quality Rule | Approval Status |
|---|---|---|---|---|---|---|---|---|
| MTR-7 | `Transaction_Ref` | `trade_id` | `assessment.md` — Source B schema | Preserve the source identifier as a string; no generated or replacement identifier. | Explicit | Missing or malformed values require approved handling. | Completeness and source-local uniqueness checks. | Proposed |
| MTR-8 | `Portfolio` | `book` | `assessment.md` — Source B schema | Map directly to canonical `book`; no meaning-changing cleansing without approval. | Explicit | Missing values require approved handling. | Completeness and consistency checks. | Proposed |
| MTR-9 | `Security` | `instrument` | `assessment.md` — Source B schema | Map directly to canonical `instrument`; no case or symbol normalization without approval. | Explicit | Missing values require approved handling. | Completeness and identifier preservation checks. | Proposed |
| MTR-10 | `Units` | `quantity` | `assessment.md` — Source B schema | Convert to an approved numeric representation for accepted records. | Explicit in principle / Derived | Invalid or missing values must not be silently corrected. | Numeric validity and approved boundary checks. | Numeric rule requires human approval |
| MTR-11 | `Trade_Price` | `price` | `assessment.md` — Source B schema | Convert to an approved numeric representation for accepted records. | Explicit in principle / Derived | Invalid or missing values must not be silently corrected. | Numeric validity and approved boundary checks. | Numeric rule requires human approval |
| MTR-12 | `CCY` | `currency` | `assessment.md` — Source B schema | Preserve the source currency initially; normalization requires an approved rule. | Explicit mapping / Proposed cleansing | Missing or malformed currency values require approved handling. | Currency validity and formatting checks. | Cleansing rule requires human approval |

## Derived Canonical Mappings

| ID | Target Field | Rule | Origin Classification | Approval Status |
|---|---|---|---|---|
| MTR-13 | `source_system` | Set to Source A or Source B according to the source dataset supplying the record. | Explicit — canonical model | Proposed |
| MTR-14 | `trade_value` | Set to quantity multiplied by price for accepted trades if this derived business rule is approved. | Derived from canonical model | Requires human approval |

## Mapping Governance

- Source fields must map only to the documented canonical fields.
- Whitespace removal, currency uppercase conversion, identifier formatting, and other corrections require explicit approved rules.
- Rejected or corrected mappings must remain traceable to their source record.
- Detailed transformation implementation is deferred to Solution Design.
