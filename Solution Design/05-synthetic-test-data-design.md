# Synthetic Test Data Design

## Scope

Define traceable synthetic fixture scenarios for generation during Package 4. No fixture file or synthetic record is created during Solution Design.

## Baseline Fixtures

- Source A baseline: `T001` and `T002` with supplied values.
- Source B baseline: `TX100` and `TX101` with supplied values.
- Both baseline and extended fixtures will use the same reusable pipeline.
- Baseline expectations must be defined independently from implementation behavior.

## Extended Synthetic Fixtures

Package 4 will generate approximately 15–20 records per source.

The exact distribution may vary only to avoid redundant scenarios or provide meaningful multiple-issue coverage.

## Scenario Register

| Scenario ID | Source | Testing Purpose | Input Issue | Requirements | Expected Outcome Status |
|---|---|---|---|---|---|
| STF-001 | Both | Valid baseline | No issue | FR-1 to FR-10 | Published if approved validations pass |
| STF-002 | A/B | Missing each source attribute | Null-like representation | DQR-1 to DQR-3 | Quarantine or approved correction pending field rule |
| STF-003 | A/B | Empty-string missing value | Empty string | DQR-1 to DQR-3 | Missing, not invalid, finding and disposition |
| STF-004 | A/B | Whitespace-only missing value | Only whitespace | DQR-1 to DQR-3 | Missing after trim; finding and disposition |
| STF-005 | A | Exact duplicate | Identical source-local record | DQR-15 to DQR-16 | One Published, additional copies Excluded with traceability |
| STF-006 | B | Exact duplicate | Identical source-local record | DQR-15 to DQR-16 | One Published, additional copies Excluded with traceability |
| STF-007 | A | Conflicting duplicate | Same ID with different attributes | DQR-17 | Quarantine conflicting group |
| STF-008 | B | Conflicting duplicate | Same ID with different attributes | DQR-17 | Quarantine conflicting group |
| STF-009 | Both | Cross-source collision | Same ID in each source | DQR-18 | Retain both otherwise valid records |
| STF-010 | A/B | Missing identifier | Null, empty or whitespace ID | DQR-14, DQR-20 | Quarantine; do not generate identifier |
| STF-011 | A/B | Identifier whitespace | Leading or trailing whitespace | DQR-12, DQR-13 | Trim; log correction; revalidate composite key |
| STF-012 | A/B | Identifier case variation | Same or conflicting mixed-case ID | DQR-18, DQR-19 | Preserve case; no case-insensitive semantics |
| STF-013 | A/B | Positive quantities | Positive integer and decimal | DR-20, NFR-10 | Published if other rules pass; final boundary pending |
| STF-014 | A/B | Negative quantity | Negative value | DR-20 | Pending business outcome; test scenario only |
| STF-015 | A/B | Zero quantity | Zero | DR-20 | Proposed invalid but requires confirmation |
| STF-016 | A/B | Fractional quantity | Decimal quantity | DR-20 | Proposed permitted but requires confirmation |
| STF-017 | A/B | Positive price | Positive | DR-21 | Published if other rules pass; final boundary pending |
| STF-018 | A/B | Negative price | Negative | DR-21 | Proposed invalid but requires confirmation |
| STF-019 | A/B | Zero price | Zero | DR-21 | Proposed invalid but requires confirmation |
| STF-020 | A/B | Fractional price | Decimal price | DR-21 | Proposed permitted but requires confirmation |
| STF-021 | A/B | Non-numeric quantity | Text in quantity | DQR-6 | Quarantine or other approved disposition; no coercion |
| STF-022 | A/B | Non-numeric price | Text in price | DQR-6 | Quarantine or other approved disposition; no coercion |
| STF-023 | A/B | Currency uppercase | Already uppercase | DQR-8 | Normalize unchanged and validate |
| STF-024 | A/B | Currency lowercase | Lowercase code | DQR-8 | Trim and uppercase |
| STF-025 | A/B | Currency mixed case | Mixed-case code | DQR-8 | Trim and uppercase |
| STF-026 | A/B | Currency whitespace | Leading and trailing whitespace | DQR-8 | Trim, uppercase and validate |
| STF-027 | A/B | Missing currency | Null or empty | DQR-8 | Quarantine or approved correction outcome |
| STF-028 | A/B | Invalid currency format | Wrong length or characters | DQR-8 | Quarantine or approved disposition |
| STF-029 | A/B | Unsupported currency | Recognizable but unsupported code | DQR-8 | Quarantine or approved disposition |
| STF-030 | A/B | Ambiguous currency symbol | Symbol without ISO code | DQR-8 | No inference; quarantine or approved disposition |
| STF-031 | A/B | Multiple issues | Missing, invalid and duplicate conditions | DQR-24 to DQR-27 | One final disposition with multiple findings |

## Missing-Value Scenarios

Missing-value scenarios will cover all six original source attributes:

- Trade identifier
- Book or portfolio
- Instrument or security
- Quantity or units
- Price or trade price
- Currency or CCY

Each scenario will distinguish null representation, empty string and whitespace-only value where applicable.

## Duplicate and Identifier Scenarios

- Exact duplicates are handled within source-local composite key context.
- Conflicting groups are quarantined without arbitrary selection.
- Cross-source collisions remain separate records.
- Case remains significant.
- Identifier whitespace is trimmed only after an approved rule and correction logging.
- Missing identifiers never receive generated replacements.

## Financial Precision Scenarios

When implemented, include values that test:

- Positive and negative sign
- Zero values
- Fractional quantities
- Fractional prices
- Decimal precision boundaries
- Trade-value calculation
- Serialization scale
- Signed versus gross trade-value interpretation

Expected outcomes remain pending where financial policy is unresolved.

## Currency Scenarios

Use locally documented currency validation reference or supported-currency list. Ambiguous symbols must not be inferred.

## Fixture Manifest

Package 4 will maintain a manifest containing:

- Scenario ID
- Source system
- Source reference
- Intended issue
- Original fixture value
- Associated requirement IDs
- Independently defined expected outcome
- Approved disposition
- Quality rule IDs
- Baseline or extended fixture classification

The processing pipeline must not consult the manifest to determine record behavior.

## Test Isolation

- No live or sensitive values are used.
- Provided baseline records remain unchanged.
- Repeated fixture generation is deterministic.
- Baseline and extended fixtures use the same pipeline.

## Requirements Mapping

| Requirement ID | Design Decision | Design Component | Status |
|---|---|---|---|
| DQR-1 to DQR-27 | Scenario coverage for quality behavior | Fixture matrix | Designed |
| PAC-5 to PAC-7 | Missing, duplicate and financial validation evidence | Fixture scenarios | Verification pending |
| PAC-12, PAC-14 | Test and error evidence | pytest fixtures | Implementation pending |
