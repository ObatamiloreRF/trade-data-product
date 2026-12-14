# Architecture and Alternatives

## Scope

Define the lightweight logical architecture for recurring processing and controlled source onboarding.

## Architectural Decisions

- Use Python, CSV inputs and outputs, JSON source configuration and `pytest`.
- Use one reusable deterministic processing engine for all approved sources.
- Retain logical Bronze, Silver and Gold boundaries without separate infrastructure.
- Keep source-specific behavior in approved configuration rather than hardcoded mapping dictionaries.
- Keep runtime processing independent from live AI services.
- Keep original source values, quality findings, canonical records and final dispositions separate.
- Stage and validate a complete candidate snapshot before activating it.

## Logical Layers

### Bronze — Source Investigation

Responsibilities:

- Read registered source files and attach source identity.
- Preserve original source values and stable source-record references.
- Check source structure and required columns.
- Profile record counts, missing values, representations, identifiers, precision and currencies.
- Detect unreadable or incompatible sources.
- Produce observed characteristics without assigning unsupported business meaning.

### Silver — Standardization and Validation

Responsibilities:

- Load approved source configuration.
- Apply configuration-driven mappings.
- Apply shared cleansing and approved source-specific normalization.
- Preserve precision during numeric parsing and calculation.
- Validate mandatory fields, financial boundaries and currencies.
- Evaluate source-local identifier groups, including invalid members.
- Resolve duplicate equivalence only after conflict precedence is established.
- Calculate `trade_value`.
- Produce quality findings and exactly one final disposition per successfully processed input record.

### Gold — Product Preparation

Responsibilities:

- Prepare canonical published records.
- Prepare quarantined and excluded records for traceability.
- Prepare signed and gross traded-value consumption.
- Reconcile source records, canonical results and consumption outputs.
- Serialize and stage candidate outputs.
- Validate candidate snapshot consistency.
- Atomically activate only a successful snapshot.

## Logical Architecture

```text
Source Registry + Approved Configurations
                    |
                    v
Bronze: source read -> original-row traceability -> profiling -> compatibility
                    |
                    v
Silver: configuration mapping -> cleansing -> Decimal processing -> quality
                    -> identifier/conflict evaluation -> duplicate handling -> disposition
                    |
                    v
Gold: row reconciliation -> financial reconciliation -> candidate canonical output
                    -> candidate consumption -> serialization validation -> snapshot activation

Workflow B: unfamiliar data -> profiling -> AI recommendations -> deterministic validation
           -> human clarification/approval -> candidate trial -> approved registration
           -> subsequent Workflow A processing
```

## Shared Components

| Component | Responsibility |
|---|---|
| Source registry | Source identity, file association, required participation and approved configuration references |
| Profiling engine | Reusable source investigation and recurring compatibility profiling |
| Mapping engine | Configuration loading, mapping validation and canonical mapping execution |
| Cleansing engine | Shared text, whitespace, currency and missing-value normalization rules |
| Financial engine | Exact Decimal parsing, trade-value calculation and exact aggregation |
| Quality engine | Rule findings, validity checks and correction traceability |
| Duplicate engine | Identifier-group conflict precedence and equivalence evaluation |
| Disposition engine | Published, Quarantined or Excluded assignment |
| Reconciliation engine | Row-level, financial and candidate-output reconciliation |
| Publication manager | Staging, manifest, validation and atomic activation |
| AI onboarding adapter | Proposal preparation and evidence capture without runtime authority |
| Approval registry | Human decision, configuration fingerprint and registration evidence |

## Operational Workflows

### Workflow A — Recurring Processing

The runtime pipeline processes the complete collection of approved source snapshots, applying loaded approved configurations and preventing incomplete candidate publication.

### Workflow B — Controlled Onboarding

1. Receive and preserve the unfamiliar source unchanged.
2. Establish an unapproved source identity.
3. Execute reusable source profiling.
4. Generate AI-assisted engineering recommendations.
5. Identify semantic ambiguity and unsupported processing conditions.
6. Deterministically validate the proposed configuration.
7. Execute isolated trial processing using existing reusable components.
8. Present recommendations, diagnostics, trial results and the exact candidate configuration for human review.
9. Capture human clarification and modifications where required.
10. Revalidate the candidate and repeat applicable trial processing whenever it changes.
11. Obtain explicit final human approval of the exact validated and trial-tested configuration.
12. Create approval evidence and verify configuration integrity.
13. Register the approved source.
14. Establish eligibility for subsequent Workflow A execution.

Trial processing never activates the source or replaces the active snapshot.

## Alternatives and Rejection Criteria

| Alternative | Decision | Rationale |
|---|---|---|
| Python and CSV | Approved | Lightweight, portable and sufficient for the prototype |
| Python and SQLite | Not required | No approved benefit currently outweighs the additional state model |
| SQL-only pipeline | Rejected | It would reduce portability and reuse of profiling and AI onboarding utilities |
| Separate transformation pipeline per source | Rejected | It conflicts with reusable configuration-driven processing |
| Live AI in recurring runtime | Rejected | Recurring processing must be deterministic and independent |
| Warehouse or orchestration platform | Rejected | It exceeds the approved lightweight scope |

## Failure Behavior

- Source-level failure blocks the affected source or required consolidated snapshot where applicable.
- Record-level failure produces findings and an approved final disposition.
- Pipeline-level failure identifies the stage and prevents candidate activation.
- A successfully completed run may contain quarantined or excluded records.
- An incomplete, unreconciled or failed run must not replace the last successful snapshot.

## Requirements Mapping

| Requirements | Design coverage |
|---|---|
| FR-1 to FR-5, FR-24 to FR-28 | Shared recurring processing and source compatibility |
| FR-25 to FR-27 | Profiling and controlled source onboarding |
| DR-1 to DR-28 | Bronze/Silver/Gold canonical processing and snapshot contract |
| DQR-24 to DQR-33 | Record and snapshot reconciliation |
| NFR-1 to NFR-19 | Reuse, reproducibility and snapshot safety |
| PAC-19 to PAC-26 | Snapshot, profiling and onboarding acceptance coverage |
