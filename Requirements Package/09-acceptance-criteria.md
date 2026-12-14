# Product Acceptance Criteria

| ID | Requirement Reference | Criterion | Verification Method | Expected Evidence | Approval Status | Status |
|---|---|---|---|---|---|---|
| PAC-1 | FR-1, FR-3 | Source A is ingested and identified with Source A provenance. | Execute approved source ingestion validation. | Reconciled record count and source provenance evidence. | Approved prototype | Not validated |
| PAC-2 | FR-2, FR-4 | Source B is ingested and identified with Source B provenance. | Execute approved source ingestion validation. | Reconciled record count and source provenance evidence. | Approved prototype | Not validated |
| PAC-3 | FR-5, FR-6, FR-9 | Source fields map into canonical attributes without changing approved source meanings. | Review mappings and execute canonical transformation tests. | Complete mapping evidence and canonical lineage. | Approved prototype | Not validated |
| PAC-4 | FR-7, FR-8, DR-17 | Approved numeric, whitespace and currency rules produce canonical values consistently. | Execute formatting and type validation tests. | Accepted values and traceable findings. | Approved prototype | Not validated |
| PAC-5 | FR-11, FR-12, DQR-14 to DQR-18 | Missing, invalid, duplicate and conflicting records receive approved traceable dispositions. | Execute representative quality scenarios. | Finding records, original values and final dispositions. | Approved prototype | Not validated |
| PAC-6 | BR-5, FR-14, FR-15, DQR-24 to DQR-27 | Every input record has exactly one final disposition in a successful run. | Reconcile input rows, findings and dispositions. | Published + Quarantined + Excluded equals input count, with no unexplained loss or duplication. | Approved prototype | Not validated |
| PAC-7 | FR-10, DR-18 to DR-21 | Accepted trade value equals units multiplied by price under approved validity and precision rules. | Execute independently calculated financial tests. | Formula, precision and independently calculated test evidence. | Approved prototype | Not validated |
| PAC-8 | FR-16, DR-26 | Currency-safe consumption reports trade counts, signed traded value and gross traded value by approved dimensions. | Execute independently calculated consumption tests. | Consumption grouped only within book and currency with no cross-currency totals. | Approved prototype | Not validated |
| PAC-9 | FR-13, DR-22, DR-23 | A consolidated canonical Trade snapshot contains only valid published records and canonical fields. | Validate publication schema and row provenance. | Canonical records matching approved source rows. | Approved prototype | Not validated |
| PAC-10 | FR-17, DR-4 to DR-8 | All source fields and derived fields have documented mappings. | Compare source schemas to the mapping register and execute mapping tests. | Complete mapping evidence and no unmapped required fields. | Approved prototype | Not validated |
| PAC-11 | FR-18, FR-19, AIGR-1 to AIGR-18 | AI-assisted onboarding proposals remain separate from recurring processing; unapproved proposals cannot influence execution; validated human-approved mappings and rules are actually used operationally. | Execute an approved onboarding fixture, compare proposal and approval records with runtime outcomes and attempt to activate rejected or unapproved proposals. | Traceable proposal, human decision, validation, deterministic approved execution and evidence that unapproved proposals, missing or invalid data and unapproved source authorization do not activate the source. | Approved prototype | Not validated |
| PAC-12 | FR-20, FR-21, FR-22, NFR-4 to NFR-10 | Core processing, tests and setup instructions are reproducible and readable. | Run the documented process and test suite. | Actual successful execution evidence only after execution. | Approved prototype | Not validated |
| PAC-13 | FR-23, NFR-15 | Recurring processing does not require undocumented credentials or a live AI service. | Reproduce setup and recurring execution. | Successful execution or documented unavailable dependency. | Approved prototype | Not validated |
| PAC-14 | FR-22, NFR-11 to NFR-13 | Pipeline failures and record-level quality findings remain distinguishable and traceable. | Test missing input, unreadable source, malformed record and execution failures. | Clear source/pipeline error status and record-level findings. | Approved prototype | Not validated |
| PAC-15 | DQR-1 to DQR-7, DR-20, DR-21 | Positive units, negative units and fractional units follow approved validity rules; zero units, negative or zero prices, missing values and invalid/non-finite values are quarantined. | Execute positive and boundary fixture tests with independent expected outcomes. | Executable boundary evidence and traceable quarantine findings. | Approved prototype | Not validated |
| PAC-16 | DQR-31, DR-14, DR-16 | Financial precision is preserved through ingestion, duplicate evaluation and publication without intermediate or publication rounding. | Execute independent precision and duplicate-equivalence tests. | Decimal-preserving inputs, calculations and outputs. | Approved prototype | Not validated |
| PAC-17 | FR-8, DQR-8, DQR-32 | Supported currencies `USD`, `CAD`, `GBP` and `EUR` normalize correctly; missing and unsupported currencies are quarantined without inference. | Execute currency fixture tests including whitespace, lowercase and `US`. | Accepted and quarantined values with original and normalized representations. | Approved prototype | Not validated |
| PAC-18 | DQR-15 to DQR-19 | Valid equivalent copies outside unresolved identifier conflicts retain one representative and exclude redundant valid copies; unresolved conflict groups quarantine every identifiable member, including invalid members; invalid values cannot become equivalent after failed conversion. | Execute exact duplicate, normalized-equivalence, conflicting-ID, invalid repeated-ID-member and invalid-value fixture tests. | Traceable representative, traceable excluded valid copies and quarantined conflict members. | Approved prototype | Not validated |
| PAC-19 | FR-24, FR-28, NFR-5, NFR-17 | Identical inputs and approved rules produce equivalent results; a subsequent successful snapshot replaces the previous snapshot with the new valid records without accumulating records; a failed required source leaves the previous snapshot unchanged; canonical and consumption outputs remain mutually consistent. | Run repeated snapshot, changed-valid-record snapshot and required-source-failure scenarios. | Repeatability evidence, replacement evidence, protected previous snapshot evidence and reconciled canonical/consumption outputs. Historical accumulation, incremental append and upsert are out of scope. | Approved prototype | Not validated |
| PAC-20 | FR-27, DQR-28, DQR-29, AIGR-6 to AIGR-12 | A compatible new source is onboarded only after profiling, semantic and quality assessment, validated proposals and human approval, and approved rules are used deterministically in operational execution. | Execute an authorized onboarding fixture and verify approved activation, rejected proposal isolation and source authorization failure behavior. | Profiling, proposal, uncertainty, human decision, validation, runtime activation evidence and traceable AI/human contributions; missing or invalid source authorization prevents activation. | Approved prototype | Not validated |
| PAC-21 | FR-26, DQR-29, NFR-18 | Additional unused columns and changed column order preserve processing; missing or renamed required columns trigger source-level controlled handling. | Execute structural-change scenarios. | Successful processing evidence or clear source block/investigation evidence. | Approved prototype | Not validated |
| PAC-22 | DR-27, DQR-18, DQR-19 | The canonical identity is `(source_system, trade_id)`, with no cross-source economic deduplication absent an authoritative rule. | Execute cross-source identifier and canonical-key tests. | Separate source records and source provenance. | Approved prototype | Not validated |
| PAC-23 | DQR-33, FR-15, DR-19 | Reconciliation verifies source-row accountability, canonical attributes, financial calculations, duplicate handling and consumption integrity. | Independently compare inputs, dispositions, canonical output and consumption output. | Row-level traceability and independent calculation evidence. | Approved prototype | Not validated |
| PAC-24 | BR-13, NFR-19 | A newly onboarded source preserves existing processing and consumption behavior while adding approved source records. | Execute onboarding regression scenarios. | Existing outputs remain equivalent except for the authorized source inclusion. | Approved prototype | Not validated |
| PAC-25 | DR-9, DR-23 | The canonical attribute name `units` is used throughout product requirements and outputs. | Review requirement and schema terminology and execute canonical contract validation. | `units` appears in the canonical contract and is the sole canonical field for signed trade units. | Approved prototype | Not validated |
| PAC-26 | FR-25 | Recurring processing performs source compatibility checks and automated profiling, applies approved handling to known conditions and identifies unfamiliar conditions for controlled investigation without publishing affected invalid data. | Execute recurring runs containing known conditions, structural changes and an unfamiliar condition. | Profiling results, compatibility findings, disposition outcomes and evidence that affected invalid records do not enter canonical or consumption publication. | Approved prototype | Not validated |

## Expected Baseline Acceptance Results

The following values are independently calculated expected acceptance results using the supplied reference datasets. They are not actual implementation execution evidence.

### Record reconciliation

| Disposition | Source A | Source B | Total |
|---|---:|---:|---:|
| Input | 20 | 20 | 40 |
| Published | 17 | 15 | 32 |
| Quarantined | 2 | 5 | 7 |
| Excluded | 1 | 0 | 1 |
| Unaccounted | 0 | 0 | 0 |

Expected Source A quarantine records:

- `T011`: missing price
- `T014`: invalid units

Expected Source B quarantine records:

- `TX110`: missing units
- `TX112`: unsupported currency `US`
- `TX113`: both conflicting records
- Missing `Transaction_Ref` record

Expected Source A exclusion:

- One redundant `T003` duplicate record

### Expected consumption baseline

| Book | Currency | Trade count | Signed traded value | Gross traded value |
|---|---|---:|---:|---:|
| `EQ_CA` | `CAD` | 6 | 63950.00 | 63950.00 |
| `EQ_EU` | `EUR` | 3 | 51097.50 | 51097.50 |
| `EQ_UK` | `GBP` | 7 | 10241.50 | 10241.50 |
| `EQ_US` | `USD` | 16 | 365904.75 | 365904.75 |

These expected results were independently verified from the supplied CSV contents under the approved prototype policies. They remain expected results until implementation execution provides actual evidence.
