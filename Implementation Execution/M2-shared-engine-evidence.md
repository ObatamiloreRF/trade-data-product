# M2 — Shared Processing Engine Evidence

## Verification

- Applicable pytest command: `python -m pytest -q`
- Result: 65 tests passed (executed).
- Dynamic-configuration evidence: `tests/test_m2_shared_engine.py` builds a registry, source configuration, approval evidence (SHA-256 over exact bytes) and input CSV in a temporary directory for `GENERIC_TEST_SOURCE`, with different column names, reordered/additional columns and a multiline quoted record, and processes them with the same engine used for Sources A and B. A mapping-swap test shows canonical units/price change when only the configuration changes; a changed-configuration-bytes test shows fail-closed rejection.
- Baseline published identities and exact trade values were checked against expectations derived independently from the reference CSVs (not from engine output).

## M2 Component Status

- IP-201 Generic CSV ingestion: implemented; source file, record ordinal and physical line preserved.
- IP-202 Structural validation: implemented; duplicate/empty headers and malformed widths controlled.
- IP-203 Recurring profiling: implemented through reusable profiling utilities.
- IP-204 Onboarding profiling: profile utility supports detailed source investigation.
- IP-205 Configuration-driven mapping: implemented through verified source configuration objects.
- IP-206 Cleansing and normalization: implemented for approved trim/currency/meaning-preserving rules.
- IP-207 Exact Decimal processing: implemented for parse, exact multiplication and exact sum/absolute utilities (`financial.py`). Integration into consumption aggregation is deferred to M3.
- IP-208 Financial validity: implemented for missing, invalid, non-finite, zero-unit and nonpositive-price rules.
- IP-209 Currency validation: implemented for USD, CAD, GBP and EUR prototype scope.
- IP-210 Identifier/conflict handling: implemented with invalid-member conflict precedence.
- IP-211 Findings and dispositions: implemented with one final disposition and multiple findings.

## Original A/B Baseline

- Combined input: 40.
- Published: 32.
- Quarantined: 7.
- Excluded: 1.
- Unaccounted: 0.
- Source A: 17 published, 2 quarantined, 1 excluded.
- Source B: 15 published, 5 quarantined, 0 excluded.

Quarantined identities:

- Source A: `T011`, `T014`.
- Source B: `TX110`, `TX112`, `TX113`, `TX113`, missing `Transaction_Ref`.

Excluded identity:

- Source A: one redundant copy of `T003`.

## Baseline Consumption Totals (verification only; consumption design is M3)

Recomputed from M2 published records during verification:

- `EQ_CA/CAD`: 6 trades, signed 63950.00, gross 63950.00.
- `EQ_EU/EUR`: 3 trades, signed 51097.50, gross 51097.50.
- `EQ_UK/GBP`: 7 trades, signed 10241.50, gross 10241.50.
- `EQ_US/USD`: 16 trades, signed 365904.75, gross 365904.75.

## Scope

Deferred: consumption/aggregation integration, reconciliation, snapshot publication and activation (M3); orchestration and Workflow A (M4); onboarding (M5); readiness (M6). `process_sources` is a temporary A/B convenience wrapper over the registry-style engine and is replaced by M4 orchestration. Source C remains undefined.

Human-approved correction: removed `required_source` from both approved source configurations so the registry is the sole authority for required participation. Approval evidence records the decision and SHA-256 fingerprints of the updated exact configuration bytes; no other mapping or validation semantics changed.
