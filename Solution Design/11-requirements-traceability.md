# Product Requirements Traceability

## Scope

Map approved Requirements Package identifiers to Solution Design components and future verification activities.

## Business and Functional Traceability

| Requirements | Design artifacts | Design components | Verification references |
|---|---|---|---|
| BR-1 to BR-5 | 01, 02, 07 | Canonical engine and consumption | PAC-1 to PAC-10, PAC-22 to PAC-25 |
| BR-6 to BR-10 | 06, 08, 09 | Governance, findings and traceability | PAC-5, PAC-11, PAC-14, PAC-20 |
| BR-11 to BR-14 | 01, 07, 08 | Recurring and onboarding workflows | PAC-19 to PAC-24, PAC-26 |
| FR-1 to FR-5 | 01, 03 | Registry, adapters and mappings | PAC-1 to PAC-3, PAC-10 |
| FR-6 to FR-10 | 02, 03, 04 | Cleansing, units, mapping and trade value | PAC-4, PAC-7, PAC-25 |
| FR-11 to FR-17 | 04, 06, 07 | Dispositions, reconciliation and consumption | PAC-5 to PAC-10 |
| FR-18 to FR-19 | 08 | Operational AI proposal and evidence | PAC-11, PAC-20 |
| FR-20 to FR-23 | 09 | Testing, usability and errors | PAC-12 to PAC-14 |
| FR-24 to FR-28 | 01, 04, 07, 08 | Snapshot, profiling and onboarding | PAC-19 to PAC-21, PAC-24, PAC-26 |

## Data and Quality Traceability

| Requirements | Design artifacts | Design components | Verification references |
|---|---|---|---|
| DR-1 to DR-13 | 02, 03, 04 | Canonical model and mapping | PAC-3, PAC-9 to PAC-10, PAC-25 |
| DR-14 to DR-21 | 02, 04 | Decimal precision and financial boundaries | PAC-7, PAC-15 to PAC-16 |
| DR-22 to DR-28 | 02, 06, 07 | Output, identity and snapshot | PAC-9, PAC-22 to PAC-23 |
| DQR-1 to DQR-13 | 04, 05 | Completeness, validity and corrections | PAC-4 to PAC-5, PAC-15 |
| DQR-14 to DQR-19 | 04, 06 | Dispositions and duplicate/conflict handling | PAC-18, PAC-22 |
| DQR-20 to DQR-27 | 06 | Findings and reconciliation | PAC-5 to PAC-6, PAC-14, PAC-23 |
| DQR-28 to DQR-33 | 01, 03, 04, 06 | Onboarding, compatibility and snapshot integrity | PAC-20 to PAC-21, PAC-23, PAC-26 |

## Non-Functional and Governance Traceability

| Requirements | Design artifacts | Design components | Verification references |
|---|---|---|---|
| NFR-1 to NFR-10 | 01, 04, 09 | Modular reuse and testability | PAC-12, PAC-15 to PAC-18 |
| NFR-11 to NFR-19 | 01, 06, 07, 09 | Reliability, snapshot safety and regression | PAC-14, PAC-19, PAC-21, PAC-24 |
| AIGR-1 to AIGR-18 | 08, 10 | Proposal governance and operational integration | PAC-11, PAC-20 |

## Verification Crosswalk

| Design component | Requirement references | Independent verification |
|---|---|---|
| Source registry and configuration authority | FR-5, FR-17, FR-27, DR-4 to DR-8 | PAC-10, PAC-20 to PAC-22 |
| Profiling and compatibility | FR-25 to FR-26, DQR-28 to DQR-29 | PAC-21, PAC-26 |
| Canonical units contract | DR-6, DR-9, DR-22 to DR-23 | PAC-9, PAC-25 |
| Financial validity and precision | DR-14, DR-18 to DR-21, DQR-4 to DQR-10 | PAC-7, PAC-15 to PAC-16 |
| Duplicate and identifier handling | DR-27, DQR-15 to DQR-19, DQR-31 | PAC-18, PAC-22 |
| DD-09 invalid identifier-group clarification | DQR-16 to DQR-17, DQR-30, PAC-18 | Conflict fixtures must include invalid repeated-ID members; no invalid duplicate removal before group resolution |
| Record reconciliation | FR-15, DQR-24 to DQR-27, DQR-33 | PAC-6, PAC-23 |
| Snapshot publication | FR-24, FR-28, NFR-17 | PAC-19 |
| Consumption | FR-16, DR-26 | PAC-8 |
| Operational AI and approval | FR-18 to FR-19, FR-27, AIGR-1 to AIGR-18 | PAC-11, PAC-20 |

## DD-09 Requirements Alignment

DQR-16 and DQR-17 now explicitly implement the approved clarification:

- Invalid members remain in source-local identifier-group evaluation.
- An unresolved repeated identifier group quarantines every member.
- Invalid records are not removed from group evaluation before conflict resolution.
- Duplicate equivalence is evaluated only after group reliability is established.

No outstanding DD-09 alignment note remains.

## Unsupported or Obsolete References

- No requirement expects canonical `quantity`.
- No requirement treats financial boundary outcomes as unresolved.
- No requirement treats final snapshot publication as append or historical accumulation.
- No requirement requires a live AI service for recurring processing.

## Outstanding Decisions

No genuinely unresolved approved business requirement is identified in this design. Routine implementation choices remain documented in this Solution Design and require human technical review only if they materially affect architecture or scope.
