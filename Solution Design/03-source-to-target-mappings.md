# Source-to-Target Mappings

## Scope

Define the approved mappings and the configuration-driven mechanism that applies them at runtime.

## Approved Source A Mapping

| Source field | Target attribute | Treatment |
|---|---|---|
| `Trade_ID` | `trade_id` | Preserve value subject to approved outer-whitespace trimming |
| `Book` | `book` | Preserve capitalization and meaningful internal whitespace |
| `Instrument` | `instrument` | Preserve capitalization and meaningful internal whitespace |
| `Quantity` | `units` | Precision-preserving decimal parsing |
| `Price` | `price` | Precision-preserving decimal parsing |
| `Currency` | `currency` | Trim outer whitespace, uppercase and validate |

## Approved Source B Mapping

| Source field | Target attribute | Treatment |
|---|---|---|
| `Transaction_Ref` | `trade_id` | Preserve value subject to approved outer-whitespace trimming |
| `Portfolio` | `book` | Preserve capitalization and meaningful internal whitespace |
| `Security` | `instrument` | Preserve capitalization and meaningful internal whitespace |
| `Units` | `units` | Precision-preserving decimal parsing |
| `Trade_Price` | `price` | Precision-preserving decimal parsing |
| `CCY` | `currency` | Trim outer whitespace, uppercase and validate |

## Derived Attributes

- `source_system` is derived from the approved source registry and never from source field values.
- `trade_value` is derived as `units * price` after units and price pass validity checks.

## Runtime Mapping Authority

Approved JSON source configuration is the sole runtime mapping authority. The mapping engine must:

1. Load the source registry entry.
2. Verify that the referenced configuration identity exists and is approved.
3. Verify the configuration fingerprint against its approval evidence.
4. Load and validate the canonical source configuration.
5. Verify required source columns exist.
6. Verify every required canonical target is mapped exactly once.
7. Verify mapped source fields exist in the source header.
8. Verify supported transformation identifiers.
9. Reject unknown canonical targets or unsupported transformations.
10. Apply the loaded mapping while preserving source-row associations.

Structural validation alone does not make a configuration operational. The configuration must be consumed by the actual transformation engine.

## Illustrative Approved Configuration Contract

```json
{
  "source_identity": "SOURCE_A",
  "configuration_id": "SOURCE_A_CONFIG_1",
  "configuration_version": "1",
  "structure": {
    "required_columns": ["Trade_ID", "Book", "Instrument", "Quantity", "Price", "Currency"]
  },
  "mappings": {
    "Trade_ID": { "target": "trade_id", "transformations": ["trim_outer_whitespace"] },
    "Book": { "target": "book", "transformations": ["trim_outer_whitespace"] },
    "Instrument": { "target": "instrument", "transformations": ["trim_outer_whitespace"] },
    "Quantity": { "target": "units", "transformations": ["parse_exact_decimal"] },
    "Price": { "target": "price", "transformations": ["parse_exact_decimal"] },
    "Currency": { "target": "currency", "transformations": ["trim_outer_whitespace", "uppercase", "validate_supported_currency"] }
  }
}
```

The example is illustrative; its exact JSON schema is an implementation detail within this contract.

## Source Registry

The source registry contains operational routing and approval references, not mapping authority. A registry entry identifies:

- Unique source identity
- Operational input file association
- Required or optional source participation
- Approved configuration identity or version reference
- Approval evidence reference

Where source identity appears in the registry and configuration, their consistency must be validated before operational use.

## Component Responsibilities and Integrity

### Source configuration

Contains source identity, configuration identity and version, required source columns, source-to-target mappings and approved supported transformations or validation rules.

### Source registry

Contains operational source identity, operational input file association, required or optional participation, approved configuration reference and approval evidence reference.

### Approval evidence

Remains separate from source configuration content and contains proposal reference, exact validated configuration fingerprint, human decision and clarification evidence, deterministic validation evidence, isolated trial evidence and approval context.

Source identity references in the registry and configuration must match. The configuration fingerprint must be calculated from configuration content that does not contain the resulting fingerprint. Any configuration modification invalidates its prior approval association and requires revalidation and explicit approval. The fingerprint provides content integrity and traceability, not enterprise authentication.

## Mapping and Configuration Failures

- Missing mapping configuration: source-level or pipeline-level failure.
- Invalid or unapproved configuration: no operational activation.
- Duplicate JSON object keys: configuration validation failure.
- Invalid JSON structure or ambiguous configuration identity: no operational activation.
- Modified configuration: approval fingerprint mismatch prevents use.
- Missing required mapping: configuration validation failure.
- Unsupported transformation identifier: candidate rejection or controlled enhancement request.
- Missing required source column: source compatibility failure.
- Duplicate source identity: registry validation failure.

## Requirements Mapping

| Requirements | Design coverage |
|---|---|
| FR-3 to FR-9, FR-27 | Approved mappings and configuration authority |
| DR-4 to DR-8, DR-12, DR-17 | Source mappings and standardization |
| DQR-9, DQR-28 to DQR-32 | Mapping compatibility and source integrity |
| AIGR-9 to AIGR-12 | Proposal separation and runtime use |
| PAC-3, PAC-10, PAC-20, PAC-22 | Mapping evidence and runtime activation |
