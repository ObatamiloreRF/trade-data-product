# Decisions and Trade-offs

## Scope

Record approved architecture, technical decisions and genuinely unresolved design questions.

## Approved Technical Decisions

| Decision ID | Topic | Selected approach | Rationale | Requirement references |
|---|---|---|---|---|
| DD-01 | Product architecture | Python, CSV, logical Bronze/Silver/Gold, one reusable engine | Lightweight, maintainable and sufficient for the prototype | BR-8, BR-11 to BR-13, NFR-1 to NFR-19 |
| DD-02 | Source configuration | JSON registry plus individual approved source configurations controlling runtime | Avoids hardcoded source mappings and supports configuration-driven onboarding | FR-5, FR-17, FR-27, DR-4 to DR-8 |
| DD-03 | Financial precision | Python `Decimal`, exact parsing and sufficient arithmetic context | Avoids binary floating-point loss and unapproved rounding | DR-14, DR-16, DR-18, DQR-31 |
| DD-04 | Snapshot publication | Staged outputs and manifest-controlled atomic activation | Protects the last successful snapshot and output consistency | FR-28, NFR-17, DQR-33 |
| DD-05 | Operational AI interface | Reusable Copilot prompt/skill or equivalent with deterministic utilities and fallback | Enables engineer-usable onboarding without live-runtime dependency | FR-18 to FR-19, FR-27, AIGR-1 to AIGR-18 |
| DD-06 | Approval integrity | Fingerprint or equivalent approval association with exact validated configuration | Prevents modification or unapproved activation | AIGR-7 to AIGR-12 |
| DD-07 | Repository organization | Separate reference, operational, onboarding, proposed, approved, evidence and output areas | Minimizes accidental activation and evidence loss | NFR-14, NFR-19 |
| DD-08 | Source C | Fully deferred to independent Quality Engineering | Ensures genuine source reusability and prevents tailoring | FR-27, PAC-20, PAC-24 |
| DD-09 | Identifier conflicts | Invalid members remain in group evaluation; unresolved conflicts quarantine every member | Prevents invalid data or failed conversion from hiding a repeated-ID conflict | DQR-16 to DQR-17, DQR-30, PAC-18 |

## Approved Business Policies Reflected in Design

- Canonical attribute is `units`; source A `Quantity` and source B `Units` remain source columns.
- Source-local identity is `(source_system, trade_id)`.
- Positive, negative and fractional units are valid.
- Zero units are quarantined.
- Positive prices are valid; negative and zero prices are quarantined.
- Missing, invalid and non-finite financial values are quarantined.
- Trade value is `units * price`.
- Supported prototype currencies are USD, CAD, GBP and EUR.
- Missing or unsupported currencies are quarantined.
- Currency aggregation is prohibited across currencies without approved FX.
- Exact duplicates and valid normalized equivalents retain one representative and exclude redundant valid copies only outside unresolved identifier conflicts.
- Conflicting source-local identifier groups are quarantined without arbitrary selection.
- Full snapshot processing replaces the previous successful snapshot after validation; no historical accumulation is required.
- AI recommendations require human review and cannot activate themselves.

## Technical Trade-offs

| Alternative | Trade-off | Selected rationale |
|---|---|---|
| Hardcoded source adapters | Simple but unsuitable for extensibility | Rejected because new sources require core code changes |
| Single registry plus mapping files | Slightly more files but clear authority | Approved for maintainability and approval fingerprinting |
| Binary float | Fast but lossy | Rejected for financial processing |
| Fixed decimal scale | Simple serialization but potentially unapproved rounding | Rejected; preserve exact values without imposed scale |
| Database-backed snapshot system | Stronger concurrency but unnecessary infrastructure | Rejected for this lightweight local product |
| Direct output writes | Simple but unsafe | Rejected in favor of staging and atomic manifest activation |
| Live AI runtime | Convenient but nondeterministic and unavailable offline | Rejected; recurring processing remains deterministic |

## Decimal Implementation Considerations

The implementation must calculate sufficient precision for operand multiplication and accumulation. It must detect inexact operations and unsupported conditions rather than silently reducing precision. Practical memory or file-size limits, if encountered, are implementation limits and require separate human review; they are not financial business rules.

## Reusable AI Interface Consideration

The preferred operational interface is a repository prompt or skill only if supported by the actual environment. If unavailable, a manual or alternative AI-assisted workflow must invoke the same deterministic profiling, validation and registration utilities.

## Genuinely Unresolved Design Decisions

No approved business policy requires reopening. Routine implementation details remain within authorized Solution Design scope. Any discovered need for a new material architectural component or business rule must be reported rather than silently approved.

## Requirements Mapping

| Requirements | Design coverage |
|---|---|
| BR-11 to BR-14 | Recurring processing, onboarding and snapshot integrity |
| DR-14 to DR-28 | Financial precision and canonical publication |
| DQR-14 to DQR-33 | Dispositions, conflicts and reconciliation |
| AIGR-1 to AIGR-18 | AI governance and approval integrity |
| PAC-15 to PAC-26 | Verification and onboarding coverage |
