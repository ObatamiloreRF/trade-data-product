# Source-to-Target Mappings

## Scope

Define deterministic mappings for both source schemas and identify the approved transformations, pending transformations and traceability for each field.

## Source A Mappings

| Source Field | Target Field | Transformation | Validation | Quality Behavior | Requirement ID | Status |
|---|---|---|---|---|---|---|
| `Trade_ID` | `trade_id` | Preserve source text; normalize approved identifier whitespace | Non-empty | Missing or whitespace-only value is Quarantined | MTR-1 | Approved key direction |
| `Book` | `book` | Preserve text; no case change | Non-empty | Missing or whitespace-only value is Quarantined | MTR-2 | Proposed |
| `Instrument` | `instrument` | Preserve text; no case change | Non-empty | Missing or whitespace-only value is Quarantined | MTR-3 | Proposed |
| `Quantity` | `quantity` | Convert to Decimal | Numeric and approved boundary rule | Invalid or missing value becomes a finding; disposition follows approved rule | MTR-4 | Proposed |
| `Price` | `price` | Convert to Decimal | Numeric and approved boundary rule | Invalid or missing value becomes a finding; disposition follows approved rule | MTR-5 | Proposed |
| `Currency` | `currency` | Trim whitespace and uppercase | Three-letter code in approved reference | Invalid or missing value becomes a finding; disposition follows approved rule | MTR-6 | Approved normalization; validation pending |

## Source B Mappings

| Source Field | Target Field | Transformation | Validation | Quality Behavior | Requirement ID | Status |
|---|---|---|---|---|---|---|
| `Transaction_Ref` | `trade_id` | Preserve source text; normalize approved identifier whitespace | Non-empty | Missing or whitespace-only value is Quarantined | MTR-7 | Approved key direction |
| `Portfolio` | `book` | Preserve text; no case change | Non-empty | Missing or whitespace-only value is Quarantined | MTR-8 | Proposed |
| `Security` | `instrument` | Preserve text; no case change | Non-empty | Missing or whitespace-only value is Quarantined | MTR-9 | Proposed |
| `Units` | `quantity` | Convert to Decimal | Numeric and approved boundary rule | Invalid or missing value becomes a finding; disposition follows approved rule | MTR-10 | Proposed |
| `Trade_Price` | `price` | Convert to Decimal | Numeric and approved boundary rule | Invalid or missing value becomes a finding; disposition follows approved rule | MTR-11 | Proposed |
| `CCY` | `currency` | Trim whitespace and uppercase | Three-letter code in approved reference | Invalid or missing value becomes a finding; disposition follows approved rule | MTR-12 | Approved normalization; validation pending |

## Derived Fields

| Target Field | Derivation | Validation | Status |
|---|---|---|---|
| `source_system` | Set to `SOURCE_A` or `SOURCE_B` from the source adapter | Must be approved enum value | Approved direction |
| `trade_value` | `quantity * price` using Decimal | Requires valid quantity and price and approved precision policy | Proposed; pending final approval |

## Cleansing and Formatting Rules

- Identifier casing is preserved.
- Identifier and general text whitespace handling is limited to deterministic approved trimming.
- Book and instrument values are not case-folded or semantically transformed.
- Currency is stripped of surrounding whitespace and converted to uppercase.
- Currency symbols are not inferred into currency codes.
- Missing null, empty and whitespace-only values are distinguished from valid values.
- Missing financial values are not imputed.
- Missing identifiers are not generated.

## Mapping Governance

- AI may propose mappings but may not directly change approved configuration.
- Structural validation confirms source columns, canonical attributes and data types.
- Human approval creates the runtime mapping configuration.
- Runtime mapping loading validates the configuration against the canonical contract before processing begins.

## Requirements Mapping

| Requirement ID | Design Decision | Design Component | Status |
|---|---|---|---|
| FR-3, MTR-1 to MTR-6 | Source A mappings | Source A adapter | Designed |
| FR-4, MTR-7 to MTR-12 | Source B mappings | Source B adapter | Designed |
| FR-6 to FR-9 | Canonical naming and provenance | Mapping and source-system enrichment | Designed |
| DR-4 to DR-8 | Canonical text, quantity, price and currency fields | Mapping contract | Designed |
| DR-11 to DR-12 | Approved text and identifier handling | Cleansing rules | Designed |
| DR-17 | Currency normalization and validation | Currency component | Proposed validation reference |
| PAC-3, PAC-10 | Mapping evidence and complete source coverage | Mapping test and traceability | Verification pending |
