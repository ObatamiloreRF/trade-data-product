# Trade Data Product — Implementation Plan

## Status

Package 3 — Implementation Planning.

This document authorizes no implementation execution. It defines sequenced tasks for Package 4 and establishes verification and approval boundaries.

## 1. Implementation Strategy

Implement a lightweight, local Python proof of concept using:

- Python and standard-library CSV, JSON, Decimal, hashlib and CLI capabilities.
- A generic source registry with separate approved source configuration files.
- One reusable processing engine for Sources A and B and future compatible sources.
- `pytest` for automated verification.
- Isolated candidate snapshots and an active snapshot manifest.
- Deterministic profiling and onboarding utilities.
- A bounded Copilot prompt or fallback interface for Workflow B.

The implementation must preserve original source values, canonical `units`, exact Decimal processing, traceable dispositions, record-level reconciliation and snapshot safety.

## 2. Workstreams

### IP-01 — Project Foundation

Establish the repository layout, selected Python environment, minimal dependencies, shared data contracts and operational workspace boundaries.

Deliverables:

- Canonical schema configuration using `units`, not `quantity`.
- Minimal package structure and diagnostic conventions.
- Workspace initialization utilities.
- Shared run identifiers, source-record references and snapshot paths.
- Setup and execution documentation prepared for Package 4 delivery.

### IP-02 — Source Management and Approval Integrity

Implement:

- A central source registry.
- Separate JSON source configuration files.
- Source and configuration identities.
- Required source participation.
- Input file associations.
- Approval evidence references.
- Strict JSON parsing with duplicate-key rejection.
- SHA-256 fingerprints calculated from exact configuration file bytes.
- Configuration loading and approval verification.
- Consistency checks across registry and configuration identities.
- Revalidation and invalidation when configuration bytes change.

### IP-03 — Reusable Ingestion and Profiling

Implement generic CSV ingestion and profiling:

- Preserve original field values and stable source-record references.
- Attach source identity and file identity.
- Record CSV ordinal and physical line where required.
- Reject duplicate, empty or ambiguous headers.
- Reject malformed record widths.
- Check required columns and source readability.
- Profile record counts, missing values, identifiers, whitespace, numbers, precision and currencies.
- Support detailed onboarding profiling and lightweight recurring compatibility profiling.
- Produce observed findings without assigning unsupported business meaning.

### IP-04 — Configuration-Driven Transformation

Implement runtime consumption of approved source configuration:

- Load source mappings from JSON configuration.
- Validate source headers and complete required mappings.
- Map source fields to canonical fields.
- Derive `source_system` from approved source identity.
- Apply supported transformations only.
- Trim applicable outer whitespace.
- Preserve capitalization and meaningful internal whitespace.
- Preserve raw and normalized values.
- Construct canonical candidates containing `units`, `price`, `currency` and derived `trade_value` eligibility.

No hardcoded source-specific mapping dictionary may bypass configuration.

### IP-05 — Exact Financial Processing

Implement controlled Python `Decimal` processing:

- Parse original numeric text directly from source text.
- Reject missing, invalid and non-finite values.
- Preserve signed and fractional units.
- Quarantine zero units, negative or zero prices and missing financial values.
- Determine sufficient arithmetic precision from operands and operations.
- Account for multiplication precision, exponent alignment and cancellation.
- Detect inexact arithmetic, overflow and unsupported technical conditions.
- Fail safely where exact processing cannot be supported within technical limits.
- Calculate exact trade values.
- Calculate exact signed and gross consumption values.
- Serialize exact decimal text without fixed-scale or unapproved rounding.
- Verify exact serialized-value round trips.

#### Exact Decimal Implementation Strategy

- Parse original numeric text with `Decimal(text)` directly; do not use `float` or scientific text conversion as an intermediate financial representation.
- Create a local arithmetic context rather than relying on the process-global default context.
- Derive multiplication precision from the combined significant digits of both operands and use a checked context that can represent the full coefficient and exponent result.
- Derive aggregation precision from the maximum adjusted exponent, minimum exponent and accumulated operand count. Include both positive and negative values so cancellation and carry are represented exactly.
- Align exponents before addition or subtraction. Preserve signed values and evaluate absolute values in a controlled context that does not silently change precision.
- Determine duplicate equivalence from exact `Decimal` values and their exact representations only after validity and identifier-group resolution. Do not normalize by lossy conversion.
- Enable traps for `Inexact`, `Rounded`, `Overflow`, `InvalidOperation` and `DivisionByZero` where applicable. Detect and report resource or exponent limits as technical failures rather than financial validation outcomes.
- Use exact coefficient and exponent serialization for `Decimal` values. Do not introduce a fixed scale or rounding policy. Numeric round-trip verification must parse serialized text back to the same `Decimal` value.

Independent verification examples:

| Scenario | Independent expected outcome |
|---|---|
| High-precision multiplication | `12345678901234567890.12345 * 9.8765 = 121932097668043209766.804253925` |
| Different exponents | `123456789.123456789 * 0.00000001 = 1.23456789123456789` |
| Signed cancellation | `-100 + 100 = 0` |
| Gross aggregation | Absolute values `18550.00 + 42000.125 = 60550.125` |
| Distinct high-precision values | `9007199254740992.000000000000000001` and `9007199254740992.000000000000000002` remain distinct |

These examples verify exact arithmetic, exponent handling and distinct-value preservation. They establish no new financial scale or limit.

### IP-06 — Data Quality and Record Disposition

Implement reusable quality rules and disposition handling:

- Supported currency validation.
- Completeness, validity and consistency findings.
- Source-local identifier groups based on `(source_system, normalized trade_id)`.
- Invalid member participation before conflict resolution.
- Conflict precedence over duplicate exclusion.
- Valid exact and normalized equivalent duplicate handling.
- Traceable redundant-copy exclusion.
- Cross-source identifier independence.
- Missing identifier quarantine.
- Multiple findings per record.
- Exactly one final disposition per successfully processed input record.

The implementation must preserve DD-09:

- Invalid members remain in repeated identifier groups.
- Unresolved conflict groups quarantine every member.
- Invalid records are not excluded as valid duplicates.
- Failed conversions cannot establish duplicate equivalence.

### IP-07 — Reconciliation

Implement two reconciliation stages.

Stage 1:

- Verify source-file and source-row accountability.
- Verify original and normalized associations.
- Verify mappings and canonical values.
- Verify exact trade-value calculations.
- Verify duplicate/conflict decisions.
- Verify every input has exactly one disposition.
- Verify the disposition equation: input = published + quarantined + excluded.

Stage 2:

- Verify serialized canonical schema and records.
- Reassociate canonical rows with source records.
- Verify exact serialized financial values.
- Verify quality and disposition output consistency.
- Verify consumption counts, signed values, gross values and currency boundaries.
- Verify candidate snapshot consistency.

Runtime reconciliation must include mutation-negative tests in addition to aggregate counts.

### IP-08 — Consumption and Publication

Implement:

- Consumption contract: `book,currency,trade_count,signed_traded_value,gross_traded_value`.
- Exact signed and absolute trade-value aggregation by book and currency.
- Candidate snapshot isolation.
- Complete candidate output generation and validation.
- Immutable activated snapshot directories.
- Candidate manifest preparation.
- Atomic `os.replace()` active-manifest replacement on the same filesystem.
- Previous snapshot preservation until activation.
- Manifest-based consumer reads.
- Controlled abandoned-candidate cleanup.
- Lightweight workspace lock coordination.
- Failure reporting for pre-commit and post-commit states.

Do not aggregate across currencies or introduce unrelated financial analytics.

### IP-09 — Workflow A

Implement one recurring workflow:

1. Resolve the operational workspace.
2. Acquire the writer lock.
3. Load and validate the source registry.
4. Verify required source participation.
5. Verify configuration fingerprints and approval evidence.
6. Ingest and preserve source rows.
7. Profile and assess compatibility.
8. Execute approved mappings and shared transformations.
9. Execute financial, quality and identifier processing.
10. Assign dispositions and reconcile source records.
11. Generate candidate canonical and consumption outputs.
12. Perform serialized candidate reconciliation.
13. Activate the snapshot and record execution results.
14. Release the writer lock.

Workflow A must remain deterministic and independent of live AI.

### IP-10 — Workflow B

Implement reusable unfamiliar-source onboarding:

1. Preserve the supplied dataset unchanged.
2. Establish an unapproved source identity.
3. Execute deterministic profiling.
4. Generate structured AI recommendations.
5. Identify semantic ambiguity and unsupported conditions.
6. Validate candidate source configuration.
7. Execute isolated trial processing.
8. Present recommendations and trial evidence for human review.
9. Capture clarification and modifications.
10. Revalidate and rerun applicable trial processing after changes.
11. Obtain explicit final human approval.
12. Create approval evidence and verify the exact configuration fingerprint.
13. Register the source for subsequent Workflow A execution.

No AI service may approve a source, publish records or modify operational output without explicit human and deterministic validation.

#### Approval and Registration Integrity

For each onboarding proposal, implementation must:

- Preserve the original AI proposal and proposed configuration reference.
- Associate human clarification, modification, rejection or approval with that proposal.
- Prohibit AI code or prompts from generating human approval evidence.
- Compute SHA-256 from the exact configuration file bytes that were validated and trial-tested.
- Store the fingerprint separately in approval evidence, not in the fingerprinted configuration content.
- Associate deterministic validation results and isolated trial results with the exact fingerprinted configuration.
- Revalidate and retrial whenever configuration bytes or relevant trial inputs change.
- Require explicit human approval of the exact validated and trial-tested configuration.
- Verify the proposal, configuration identity, fingerprint, validation evidence and registration state atomically enough for local operation.
- Reject registration if fingerprint, configuration bytes, source identity or approval evidence is inconsistent.
- Verify the exact loaded configuration bytes against the approved fingerprint again at recurring runtime use.
- Reject configuration modification between validation, approval, registration and runtime use.

A fingerprint is an integrity control and not proof of human identity or approval. Distinguish approved A/B baseline authorization from future AI-assisted source onboarding approval.

### IP-11 — Operational Usability and Reviewer Reproducibility

Plan:

- Unified CLI subcommands: `init`, `run`, `profile`, `validate`, `trial`, `register` and `inspect`.
- Clean A/B baseline workspace initialization.
- Independent onboarding workspace initialization.
- Preservation of completed evidence without reversing clean registration.
- Clear operational errors and output discovery.
- A reusable Copilot prompt file, preferred at `.github/prompts/onboard-source.prompt.md` if supported.
- A manual or alternative AI-assisted fallback using the same utilities.
- The final README updated only after actual interfaces and behavior are verified.

No separate application or processing engine may support the completed demonstration state.

### IP-12 — Implementation Verification

Plan verification for:

- Component behavior.
- Positive, negative and boundary conditions.
- Structural validation.
- Configuration approval and fingerprint integrity.
- Exact arithmetic.
- Duplicate and conflict handling.
- Source-record lineage.
- Two reconciliation stages.
- Snapshot success and failure.
- Writer coordination and stale locks.
- Workspace isolation.
- Workflow A integration and regression.
- Generic Workflow B onboarding using independent development fixtures.
- Independent A/B baseline acceptance.

Expected outcomes must be established independently of the implementation under test.

## Target Repository Structure

```text
trade-data-product/
├── src/trade_data_product/
│   ├── cli.py
│   ├── registry.py
│   ├── profiling.py
│   ├── mappings.py
│   ├── transformation.py
│   ├── financial.py
│   ├── quality.py
│   ├── reconciliation.py
│   ├── publication.py
│   ├── onboarding.py
│   ├── approval.py
│   └── workspace.py
├── reference/source_data/
├── config/registry.json
├── config/templates/
├── config/proposed/
├── config/approved/
├── data/operational/
├── data/onboarding/
├── data/workspaces/
├── evidence/ai/
├── evidence/approvals/
├── evidence/trials/
├── evidence/quality_engineering/
├── snapshots/active_manifest.json
├── snapshots/candidates/
├── snapshots/activated/
├── fixtures/baseline/
├── fixtures/independent/
├── tests/
├── .github/prompts/onboard-source.prompt.md
└── Implementation Plan/implementation_plan.md
```

Operational input, proposed configuration and approval evidence remain separate from approved runtime configuration and active snapshots. Clean workspace initialization must not overwrite evidence or existing workspaces.

## 3. Task Register

Task identifiers are milestone-based and explicit:

- `IP-101` through `IP-108`: M1 Foundation.
- `IP-201` through `IP-211`: M2 Shared Processing Engine.
- `IP-301` through `IP-308`: M3 Output Integrity.
- `IP-401` through `IP-404`: M4 Workflow A and baseline CLI capabilities.
- `IP-501` through `IP-506`: M5 Workflow B and onboarding CLI capabilities.
- `IP-601` through `IP-604`: M6 Product readiness and complete CLI integration.

Dependencies use explicit task identifiers only. Task ranges such as `IP-306 to IP-307` are not dependencies.

| ID | Milestone | Task objective | Requirements/design references | Dependencies | Principal files or components | Verification and completion | Approval | Status |
|---|---|---|---|---|---|---|---|---|
| IP-101 | M1 | Establish repository and workspace contracts | NFR-1 to NFR-19, SD 01/09 | None | `pyproject.toml`, package layout, workspace utilities | Structure is reproducible and documented in execution evidence | No | Not started |
| IP-102 | M1 | Define canonical `units` contract | DR-1 to DR-28, SD 02 | IP-101 | Canonical schema and shared types | Schema uses `units`; source column names remain unchanged | No | Not started |
| IP-103 | M1 | Implement strict duplicate-key JSON parsing | IPD-02, IPD-08, SD 03/04 | IP-101, IP-102 | Strict JSON utility | Duplicate keys, malformed structures and invalid types fail safely | No | Not started |
| IP-104 | M1 | Implement source registry | FR-24 to FR-27, DR-27 to DR-28, SD 03 | IP-102, IP-103 | Registry loader and source models | Required/optional sources, file paths and identity validated | No | Not started |
| IP-105 | M1 | Implement source configuration contract | FR-5, FR-17, FR-27, SD 03 | IP-103, IP-104 | JSON source configuration loader | Required mappings and supported transformations validated | No | Not started |
| IP-106 | M1 | Implement SHA-256 fingerprinting | IPD-02, DD-06, SD 03/08 | IP-103, IP-105 | Fingerprint utility | Exact file-byte fingerprints and modification detection pass | No | Not started |
| IP-107 | M1 | Implement approval evidence contract | AIGR-7 to AIGR-12, SD 03/08 | IP-105, IP-106 | Approval evidence structures | Proposal, fingerprint, validation, trial and human decision are associated exactly | Human approval workflow | Not started |
| IP-108 | M1 | Implement workspace initialization foundations | IPD-09, SD 09 | IP-101, IP-104 | Workspace initializer | Clean isolated workspace can be created without overwriting evidence | No | Not started |
| IP-201 | M2 | Implement generic CSV ingestion | FR-1 to FR-4, SD 01/04 | IP-104, IP-108 | Source adapters | Records, source IDs and stable ordinals produced | No | Not started |
| IP-202 | M2 | Implement structural CSV validation | FR-25 to FR-26, IPD-08 | IP-201 | Ingestion/profiling utility | Duplicate/empty headers and malformed widths reject safely | No | Not started |
| IP-203 | M2 | Implement recurring profiling | FR-25, DQR-28 to DQR-33 | IP-202 | Profiling utility | Compatibility observations returned without source mutation | No | Not started |
| IP-204 | M2 | Implement detailed onboarding profiling | FR-27, SD 08/09 | IP-203 | Profiling utility | Detailed structure and quality observations produced | No | Not started |
| IP-205 | M2 | Implement configuration-driven mapping | FR-5 to FR-9, SD 03/04 | IP-105, IP-201 | Mapping engine | Approved JSON mapping controls runtime transformation | No | Not started |
| IP-206 | M2 | Implement cleansing and normalization | DR-11 to DR-17 | IP-205 | Cleansing functions | Outer whitespace/currency rules preserve raw values | No | Not started |
| IP-207 | M2 | Implement exact Decimal processing | DR-14, DR-16, DR-18 to DR-21 | IP-205 | Financial utility | Exact parsing, multiplication, aggregation and inexact detection pass | No | Not started |
| IP-208 | M2 | Implement financial validity | DQR-4 to DQR-7 | IP-207 | Quality engine | Unit/price boundaries and non-finite values quarantine correctly | No | Not started |
| IP-209 | M2 | Implement currency validation | DR-17, DQR-8, DQR-32 | IP-206 | Currency utility | USD/CAD/GBP/EUR accepted; unsupported/missing quarantined | No | Not started |
| IP-210 | M2 | Implement identifier groups and conflicts | DQR-15 to DQR-19, DD-09 | IP-201, IP-206, IP-208, IP-209 | Duplicate engine | Normalized IDs, completed validity and conflict precedence pass | No | Not started |
| IP-211 | M2 | Implement findings and dispositions | DQR-20 to DQR-27 | IP-208, IP-209, IP-210 | Quality/disposition engine | Exactly one final disposition and multiple findings pass | No | Not started |
| IP-301 | M3 | Implement Stage 1 reconciliation | DQR-24 to DQR-33 | IP-211 | Reconciliation utility | Source-row, mapping and financial mutation tests pass | No | Not started |
| IP-302 | M3 | Implement signed/gross consumption | FR-16, DR-26 | IP-207, IP-211 | Consumption module | Exact currency-group measures pass | No | Not started |
| IP-305 | M3 | Implement snapshot staging | FR-28, NFR-17 | IP-301, IP-302 | Snapshot utility | Candidate isolated and previous snapshot preserved | No | Not started |
| IP-303 | M3 | Implement candidate output generation | FR-13, DR-22 to DR-24 | IP-305, IP-301, IP-302 | Publication module | Candidate canonical/consumption files serialize consistently | No | Not started |
| IP-304 | M3 | Implement Stage 2 reconciliation | DQR-33, PAC-23 | IP-303 | Reconciliation utility | Serialized values and associations pass mutation tests | No | Not started |
| IP-306 | M3 | Implement atomic manifest activation | IPD-03 | IP-304, IP-305 | Publication manager | `os.replace()` commit preserves active snapshot on failure | No | Not started |
| IP-307 | M3 | Implement writer lock | IPD-04 | IP-305 | Lock utility | Safe acquisition, stale-lock handling and release pass | No | Not started |
| IP-308 | M3 | Implement controlled candidate cleanup | IPD-04 | IP-305, IP-307 | Cleanup utility | Abandoned candidates remain inactive; active evidence protected | No | Not started |
| IP-401 | M4 | Integrate Workflow A | FR-24 to FR-28 | IP-211, IP-301, IP-302, IP-304, IP-305, IP-306, IP-307, IP-308 | Workflow A runner | Complete recurring execution and reporting pass | Human milestone approval | Not started |
| IP-402 | M4 | Implement operational `init`, `run` and `inspect` CLI | IPD-06, NFR-14 | IP-108, IP-401 | CLI foundations | Clean baseline initialization and operational result inspection pass | No | Not started |
| IP-403 | M4 | Configure and verify original A/B sources | FR-1 to FR-10, PAC-1 to PAC-10, PAC-12 to PAC-19, PAC-21 to PAC-26 | IP-401, IP-402, IP-105, IP-106 | Approved A/B configs and baseline | Independent 40-record baseline and A/B regression pass | Human milestone approval | Not started |
| IP-404 | M4 | Implement repeat, changed-input and failure runs | FR-24, FR-28 | IP-403, IP-306, IP-307 | Workflow A tests | Repeatability and failure preservation pass | No | Not started |
| IP-501 | M5 | Implement proposal and structured recommendation generation | FR-18 to FR-19, AIGR-1 to AIGR-18 | IP-204, IP-205 | AI onboarding utility | Structured recommendation evidence produced | No | Not started |
| IP-502 | M5 | Implement candidate validation and trial processing | FR-27, PAC-20 | IP-501, IP-205, IP-206, IP-207, IP-208, IP-209, IP-210, IP-211, IP-301, IP-302, IP-304 | Onboarding and trial utilities | Trial never activates source or snapshot | No | Not started |
| IP-503 | M5 | Implement approval evidence and fingerprint verification | IPD-06, AIGR-7 to AIGR-12 | IP-502, IP-105, IP-106, IP-107 | Approval utility | Exact validated/trial-tested bytes require explicit final approval | Human approval boundary | Not started |
| IP-504 | M5 | Implement source registration | FR-27, DQR-28 to DQR-29 | IP-503, IP-103, IP-104, IP-307 | Registry registration utility | Registry/config become operational only after approval | No | Not started |
| IP-505 | M5 | Implement `profile`, `validate`, `trial` and `register` CLI capabilities | IPD-06 | IP-204, IP-502, IP-503, IP-504 | Onboarding CLI utilities | Onboarding subcommands isolate trial and require approval | No | Not started |
| IP-506 | M5 | Implement operational Copilot prompt/fallback | IPD-05 | IP-501, IP-502, IP-503, IP-504, IP-505 | Prompt/fallback interface | Supported interface or fallback verified; no manual-AI misrepresentation | Human interface approval | Not started |
| IP-601 | M6 | Implement complete unified CLI integration | IPD-06 | IP-402, IP-403, IP-505, IP-506 | Unified CLI entry point | All seven subcommands integrate consistently | No | Not started |
| IP-602 | M6 | Implement clean/completed workspace isolation | IPD-09 | IP-601, IP-108 | Workspace utilities | Clean baseline and evidence-preserving completed state verified | No | Not started |
| IP-603 | M6 | Produce setup and reviewer instructions | FR-21, NFR-14 | IP-601, IP-602 | Product documentation | Commands match actual executable behavior | No | Not started |
| IP-604 | M6 | Execute complete implementation regression | All applicable requirements | IP-402, IP-403, IP-505, IP-506, IP-601, IP-602, IP-603 | Test suite and evidence | Independent baseline and integration evidence pass | Human milestone approval | Not started |

### Dependency Audit Criteria

The dependency audit reads the actual `Dependencies` table column. It requires explicit task identifiers, no self/circular dependencies and no dependency on a later milestone.

## 4. Milestones and Checkpoints

### M1 — Foundation

- Repository/workspace contracts established.
- Canonical `units` contract implemented.
- Source registry and configuration contracts verified.
- Strict JSON parsing and SHA-256 approval integrity implemented.
- Workspace initialization foundations, including safe clean-workspace creation, verified.
- No runtime implementation claims before verification.

Human checkpoint: approve foundation interfaces and repository migration plan, based on actual setup/configuration verification evidence. Recommended commit: M1 foundation only.

### M2 — Shared Processing Engine

- Generic ingestion and profiling implemented.
- Configuration consumes mappings at runtime.
- Exact Decimal and data-quality behavior implemented.
- DD-09 conflict precedence implemented.

Human checkpoint: approve component evidence and resolve only genuine technical limitations. Recommended commit: M2 shared engine only.

### M3 — Output Integrity

- Both reconciliation stages implemented.
- Signed/gross consumption verified.
- Candidate snapshots and manifest activation implemented.
- Writer lock and cleanup implemented.

Human checkpoint: approve publication mechanics and independent negative tests. Recommended commit: M3 output integrity only.

### M4 — Workflow A

- Complete recurring execution implemented.
- Operational `init`, `run` and `inspect` capabilities delivered and tested.
- Original A/B 40-record baseline independently verified.
- Repeat and failed snapshot scenarios verified.

Human checkpoint: approve baseline execution evidence before Workflow B integration. Recommended commit: M4 Workflow A only.

### M5 — Workflow B

Implement reusable unfamiliar-source onboarding:

1. Preserve the supplied dataset unchanged.
2. Establish an unapproved source identity.
3. Execute deterministic profiling.
4. Generate structured AI recommendations.
5. Identify semantic ambiguity and unsupported conditions.
6. Validate candidate source configuration.
7. Execute isolated trial processing.
8. Present recommendations and trial evidence for human review.
9. Capture clarification and modifications.
10. Revalidate and rerun applicable trial processing after changes.
11. Obtain explicit final human approval.
12. Create approval evidence and verify the exact configuration fingerprint.
13. Register the source for subsequent Workflow A execution.

No AI service may approve a source, publish records or modify operational output without explicit human and deterministic validation.

#### Approval and Registration Integrity

For each onboarding proposal, implementation must:

- Preserve the original AI proposal and proposed configuration reference.
- Associate human clarification, modification, rejection or approval with that proposal.
- Prohibit AI code or prompts from generating human approval evidence.
- Compute SHA-256 from the exact configuration file bytes that were validated and trial-tested.
- Store the fingerprint separately in approval evidence, not in the fingerprinted configuration content.
- Associate deterministic validation results and isolated trial results with the exact fingerprinted configuration.
- Revalidate and retrial whenever configuration bytes or relevant trial inputs change.
- Require explicit human approval of the exact validated and trial-tested configuration.
- Verify the proposal, configuration identity, fingerprint, validation evidence and registration state atomically enough for local operation.
- Reject registration if fingerprint, configuration bytes, source identity or approval evidence is inconsistent.
- Verify the exact loaded configuration bytes against the approved fingerprint again at recurring runtime use.
- Reject configuration modification between validation, approval, registration and runtime use.

A fingerprint is an integrity control and not proof of human identity or approval. Distinguish approved A/B baseline authorization from future AI-assisted source onboarding approval.

### IP-11 — Operational Usability and Reviewer Reproducibility

Plan:

- Unified CLI subcommands: `init`, `run`, `profile`, `validate`, `trial`, `register` and `inspect`.
- Clean A/B baseline workspace initialization.
- Independent onboarding workspace initialization.
- Preservation of completed evidence without reversing clean registration.
- Clear operational errors and output discovery.
- A reusable Copilot prompt file, preferred at `.github/prompts/onboard-source.prompt.md` if supported.
- A manual or alternative AI-assisted fallback using the same utilities.
- The final README updated only after actual interfaces and behavior are verified.

No separate application or processing engine may support the completed demonstration state.

### IP-12 — Implementation Verification

Plan verification for:

- Component behavior.
- Positive, negative and boundary conditions.
- Structural validation.
- Configuration approval and fingerprint integrity.
- Exact arithmetic.
- Duplicate and conflict handling.
- Source-record lineage.
- Two reconciliation stages.
- Snapshot success and failure.
- Writer coordination and stale locks.
- Workspace isolation.
- Workflow A integration and regression.
- Generic Workflow B onboarding using independent development fixtures.
- Independent A/B baseline acceptance.

Expected outcomes must be established independently of the implementation under test.

## 3. Task Register

Task identifiers are milestone-based and explicit:

- `IP-101` through `IP-108`: M1 Foundation.
- `IP-201` through `IP-211`: M2 Shared Processing Engine.
- `IP-301` through `IP-308`: M3 Output Integrity.
- `IP-401` through `IP-404`: M4 Workflow A and baseline CLI capabilities.
- `IP-501` through `IP-506`: M5 Workflow B and onboarding CLI capabilities.
- `IP-601` through `IP-604`: M6 Product readiness and complete CLI integration.

Dependencies use explicit task identifiers only. Task ranges such as `IP-306 to IP-307` are not dependencies.

| ID | Milestone | Task objective | Requirements/design references | Dependencies | Principal files or components | Verification and completion | Approval | Status |
|---|---|---|---|---|---|---|---|---|
| IP-101 | M1 | Establish repository and workspace contracts | NFR-1 to NFR-19, SD 01/09 | None | `pyproject.toml`, package layout, workspace utilities | Structure is reproducible and documented in execution evidence | No | Not started |
| IP-102 | M1 | Define canonical `units` contract | DR-1 to DR-28, SD 02 | IP-101 | Canonical schema and shared types | Schema uses `units`; source column names remain unchanged | No | Not started |
| IP-103 | M1 | Implement strict duplicate-key JSON parsing | IPD-02, IPD-08, SD 03/04 | IP-101, IP-102 | Strict JSON utility | Duplicate keys, malformed structures and invalid types fail safely | No | Not started |
| IP-104 | M1 | Implement source registry | FR-24 to FR-27, DR-27 to DR-28, SD 03 | IP-102, IP-103 | Registry loader and source models | Required/optional sources, file paths and identity validated | No | Not started |
| IP-105 | M1 | Implement source configuration contract | FR-5, FR-17, FR-27, SD 03 | IP-103, IP-104 | JSON source configuration loader | Required mappings and supported transformations validated | No | Not started |
| IP-106 | M1 | Implement SHA-256 fingerprinting | IPD-02, DD-06, SD 03/08 | IP-103, IP-105 | Fingerprint utility | Exact file-byte fingerprints and modification detection pass | No | Not started |
| IP-107 | M1 | Implement approval evidence contract | AIGR-7 to AIGR-12, SD 03/08 | IP-105, IP-106 | Approval evidence structures | Proposal, fingerprint, validation, trial and human decision are associated exactly | Human approval workflow | Not started |
| IP-108 | M1 | Implement workspace initialization foundations | IPD-09, SD 09 | IP-101, IP-104 | Workspace initializer | Clean isolated workspace can be created without overwriting evidence | No | Not started |
| IP-201 | M2 | Implement generic CSV ingestion | FR-1 to FR-4, SD 01/04 | IP-104, IP-108 | Source adapters | Records, source IDs and stable ordinals produced | No | Not started |
| IP-202 | M2 | Implement structural CSV validation | FR-25 to FR-26, IPD-08 | IP-201 | Ingestion/profiling utility | Duplicate/empty headers and malformed widths reject safely | No | Not started |
| IP-203 | M2 | Implement recurring profiling | FR-25, DQR-28 to DQR-33 | IP-202 | Profiling utility | Compatibility observations returned without source mutation | No | Not started |
| IP-204 | M2 | Implement detailed onboarding profiling | FR-27, SD 08/09 | IP-203 | Profiling utility | Detailed structure and quality observations produced | No | Not started |
| IP-205 | M2 | Implement configuration-driven mapping | FR-5 to FR-9, SD 03/04 | IP-105, IP-201 | Mapping engine | Approved JSON mapping controls runtime transformation | No | Not started |
| IP-206 | M2 | Implement cleansing and normalization | DR-11 to DR-17 | IP-205 | Cleansing functions | Outer whitespace/currency rules preserve raw values | No | Not started |
| IP-207 | M2 | Implement exact Decimal processing | DR-14, DR-16, DR-18 to DR-21 | IP-205 | Financial utility | Exact parsing, multiplication, aggregation and inexact detection pass | No | Not started |
| IP-208 | M2 | Implement financial validity | DQR-4 to DQR-7 | IP-207 | Quality engine | Unit/price boundaries and non-finite values quarantine correctly | No | Not started |
| IP-209 | M2 | Implement currency validation | DR-17, DQR-8, DQR-32 | IP-206 | Currency utility | USD/CAD/GBP/EUR accepted; unsupported/missing quarantined | No | Not started |
| IP-210 | M2 | Implement identifier groups and conflicts | DQR-15 to DQR-19, DD-09 | IP-201, IP-206, IP-208, IP-209 | Duplicate engine | Normalized IDs, completed validity and conflict precedence pass | No | Not started |
| IP-211 | M2 | Implement findings and dispositions | DQR-20 to DQR-27 | IP-208, IP-209, IP-210 | Quality/disposition engine | Exactly one final disposition and multiple findings pass | No | Not started |
| IP-301 | M3 | Implement Stage 1 reconciliation | DQR-24 to DQR-33 | IP-211 | Reconciliation utility | Source-row, mapping and financial mutation tests pass | No | Not started |
| IP-302 | M3 | Implement signed/gross consumption | FR-16, DR-26 | IP-207, IP-211 | Consumption module | Exact currency-group measures pass | No | Not started |
| IP-305 | M3 | Implement snapshot staging | FR-28, NFR-17 | IP-301, IP-302 | Snapshot utility | Candidate isolated and previous snapshot preserved | No | Not started |
| IP-303 | M3 | Implement candidate output generation | FR-13, DR-22 to DR-24 | IP-305, IP-301, IP-302 | Publication module | Candidate canonical/consumption files serialize consistently | No | Not started |
| IP-304 | M3 | Implement Stage 2 reconciliation | DQR-33, PAC-23 | IP-303 | Reconciliation utility | Serialized values and associations pass mutation tests | No | Not started |
| IP-306 | M3 | Implement atomic manifest activation | IPD-03 | IP-304, IP-305 | Publication manager | `os.replace()` commit preserves active snapshot on failure | No | Not started |
| IP-307 | M3 | Implement writer lock | IPD-04 | IP-305 | Lock utility | Safe acquisition, stale-lock handling and release pass | No | Not started |
| IP-308 | M3 | Implement controlled candidate cleanup | IPD-04 | IP-305, IP-307 | Cleanup utility | Abandoned candidates remain inactive; active evidence protected | No | Not started |
| IP-401 | M4 | Integrate Workflow A | FR-24 to FR-28 | IP-211, IP-301, IP-302, IP-304, IP-305, IP-306, IP-307, IP-308 | Workflow A runner | Complete recurring execution and reporting pass | Human milestone approval | Not started |
| IP-402 | M4 | Implement operational `init`, `run` and `inspect` CLI | IPD-06, NFR-14 | IP-108, IP-401 | CLI foundations | Clean baseline initialization and operational result inspection pass | No | Not started |
| IP-403 | M4 | Configure and verify original A/B sources | FR-1 to FR-10, PAC-1 to PAC-10, PAC-12 to PAC-19, PAC-21 to PAC-26 | IP-401, IP-402, IP-105, IP-106 | Approved A/B configs and baseline | Independent 40-record baseline and A/B regression pass | Human milestone approval | Not started |
| IP-404 | M4 | Implement repeat, changed-input and failure runs | FR-24, FR-28 | IP-403, IP-306, IP-307 | Workflow A tests | Repeatability and failure preservation pass | No | Not started |
| IP-501 | M5 | Implement proposal and structured recommendation generation | FR-18 to FR-19, AIGR-1 to AIGR-18 | IP-204, IP-205 | AI onboarding utility | Structured recommendation evidence produced | No | Not started |
| IP-502 | M5 | Implement candidate validation and trial processing | FR-27, PAC-20 | IP-501, IP-205, IP-206, IP-207, IP-208, IP-209, IP-210, IP-211, IP-301, IP-302, IP-304 | Onboarding and trial utilities | Trial never activates source or snapshot | No | Not started |
| IP-503 | M5 | Implement approval evidence and fingerprint verification | IPD-06, AIGR-7 to AIGR-12 | IP-502, IP-105, IP-106, IP-107 | Approval utility | Exact validated/trial-tested bytes require explicit final approval | Human approval boundary | Not started |
| IP-504 | M5 | Implement source registration | FR-27, DQR-28 to DQR-29 | IP-503, IP-103, IP-104, IP-307 | Registry registration utility | Registry/config become operational only after approval | No | Not started |
| IP-505 | M5 | Implement `profile`, `validate`, `trial` and `register` CLI capabilities | IPD-06 | IP-204, IP-502, IP-503, IP-504 | Onboarding CLI utilities | Onboarding subcommands isolate trial and require approval | No | Not started |
| IP-506 | M5 | Implement operational Copilot prompt/fallback | IPD-05 | IP-501, IP-502, IP-503, IP-504, IP-505 | Prompt/fallback interface | Supported interface or fallback verified; no manual-AI misrepresentation | Human interface approval | Not started |
| IP-601 | M6 | Implement complete unified CLI integration | IPD-06 | IP-402, IP-403, IP-505, IP-506 | Unified CLI entry point | All seven subcommands integrate consistently | No | Not started |
| IP-602 | M6 | Implement clean/completed workspace isolation | IPD-09 | IP-601, IP-108 | Workspace utilities | Clean baseline and evidence-preserving completed state verified | No | Not started |
| IP-603 | M6 | Produce setup and reviewer instructions | FR-21, NFR-14 | IP-601, IP-602 | Product documentation | Commands match actual executable behavior | No | Not started |
| IP-604 | M6 | Execute complete implementation regression | All applicable requirements | IP-402, IP-403, IP-505, IP-506, IP-601, IP-602, IP-603 | Test suite and evidence | Independent baseline and integration evidence pass | Human milestone approval | Not started |

### Controlled Migration Sequence

1. Preserve original reference datasets and existing evidence outside implementation migration targets.
2. Add canonical `units`, registry and configuration contracts before modifying transformation code.
3. Adapt tests to independent expectations before replacement modules are trusted.
4. Replace hardcoded mappings and transformations with configuration-consumed shared modules.
5. Replace count-only reconciliation and direct writes with staged reconciled publication.
6. Extend quality and duplicate tests for DD-09 invalid-member conflict precedence.
7. Rebuild stale generated outputs only after approved A/B baseline execution succeeds.
8. Replace README behavior only after actual interfaces and evidence exist.

Obsolete components may remain isolated until replacement verification is complete.

## Requirements Coverage Map

| Requirement area | Implementation tasks | Verification evidence |
|---|---|---|
| Mandatory completeness and no imputation | IP-202, IP-211, IP-301 | Missing-value, association and disposition tests |
| Original-value preservation and corrections | IP-201, IP-206, IP-211 | Raw/normalized lineage and approved-correction tests |
| Record findings and human investigation status | IP-211 | Multi-finding, investigation and final-disposition tests |
| DQR-16/DQR-17 conflict precedence | IP-210, IP-211, IP-301 | Invalid repeated-ID, mixed conflict and mutation-negative tests |
| Unfamiliar-condition detection | IP-204, IP-502, IP-505 | Generic profiling and unsupported-condition trials |
| AI rationale and uncertainty | IP-501, IP-506 | Structured recommendation evidence and review tests |
| Human correction/rejection | IP-503, IP-504 | Approval and rejection evidence tests |
| Actual AI execution evidence | IP-501, IP-506, IP-604 | Captured actual interaction; no fabricated improvement claim |
| Observable AI improvement | IP-506, IP-604 | Independent qualitative or measured evidence |
| Existing-source regression | IP-403, IP-604 | A/B rerun after onboarding implementation |
| A/B baseline acceptance | IP-402, IP-403, IP-604 | Independent 40-record, disposition and consumption verification |
| AI onboarding acceptance | IP-502, IP-503, IP-504, IP-506, IP-604 | M5 generic onboarding evidence plus final independent Quality Engineering acceptance |

## 7. Verification Strategy

Plan verification for:

- Component behavior.
- Positive, negative and boundary conditions.
- Structural validation.
- Configuration approval and fingerprint integrity.
- Exact arithmetic.
- Duplicate and conflict handling.
- Source-record lineage.
- Two reconciliation stages.
- Snapshot success and failure.
- Writer coordination and stale locks.
- Workspace isolation.
- Workflow A integration and regression.
- Generic Workflow B onboarding using independent development fixtures.
- Independent A/B baseline acceptance.

Expected outcomes must be established independently of the implementation under test.
