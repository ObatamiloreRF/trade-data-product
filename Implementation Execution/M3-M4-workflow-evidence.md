# M3 and M4 — Output Integrity and Workflow A Evidence

## Verification

- Command: `python -m pytest` (repository root).
- Result: 113 passed (executed), of which 48 are new in `tests/test_m3_m4_workflow.py`; the 65 earlier tests still pass.
- Expected outcomes in the new tests are literals derived independently from the reference CSVs (published identities and exact trade values) and from the approved acceptance table (consumption), not from engine output.
- Reconciliation tests are mutation-negative: Stage 1 is mutated in memory (book, units, precision, trade value, dropped record, double-counted record, published conflict member, un-excluded duplicate, dropped finding) and Stage 2 is mutated on serialized candidate files (values, schema membership, consumption measures, ordering, snapshot identity, lineage/finding/quarantine membership, post-hash tampering). The unmutated baseline reports no failed check.

## Task Status

| Task | Status | Implementation |
|---|---|---|
| IP-301 Stage 1 reconciliation | Implemented | `reconciliation.reconcile_stage1`: source accountability against independent file record counts, exactly-one disposition, disposition equation, canonical attributes re-derived from original values and the approved mapping, exact `units * price`, published identity uniqueness, DD-09 group decisions, finding/disposition consistency |
| IP-302 Signed/gross consumption | Implemented | `publication.aggregate_traded_value` (book and currency only, exact `exact_sum`/`exact_abs`, sorted output) |
| IP-303 Candidate output generation | Implemented | `publication.write_candidate_outputs`: canonical, consumption, quarantine, exclusion, findings and lineage CSVs; `reconciliation.json`; `execution_summary.json` |
| IP-304 Stage 2 reconciliation | Implemented | `reconciliation.reconcile_stage2`: file integrity and identity, schemas, exact serialized values, re-association of each canonical row with lineage original values, disposition/finding outputs, snapshot identity, consumption recomputed from serialized canonical rows |
| IP-305 Snapshot staging | Implemented | `snapshot.stage_candidate`, `write_candidate_manifest` under `snapshots/candidates/<snapshot_id>/` |
| IP-306 Atomic manifest activation | Implemented | `snapshot.activate_snapshot`: candidate moved to `snapshots/activated/`, files made read-only, commit by `os.replace` of `snapshots/active_manifest.json`; the candidate is restored if the commit fails |
| IP-307 Writer lock | Implemented | `snapshot.writer_lock`: exclusive `snapshots/writer.lock`; stale only when recorded by this host for a process that no longer exists; unreadable or foreign-host locks are never broken |
| IP-308 Candidate cleanup | Implemented | `snapshot.cleanup_candidates` runs under the lock; removes only abandoned candidate directories and a leftover manifest temp file |
| IP-401 Workflow A | Implemented | `workflow.run_workflow_a`: lock, registry, approved configuration verification, shared engine, Stage 1, candidate outputs, Stage 2, manifest, activation, report; run evidence in `evidence/runs/<snapshot_id>.json` |
| IP-402 CLI `init`, `run`, `inspect` | Implemented | `cli.py`, `python -m trade_data_product` |
| IP-403 A/B baseline verification | Implemented | Independent 40/32/7/1/0 baseline, identities, values and consumption verified |
| IP-404 Repeat, changed-input, failure runs | Implemented | Verified by tests and the demonstration below |

## Workflow A Execution (independent workspace)

Commands, run from the repository root:

```text
python -m trade_data_product init data/workspaces/baseline_demo
python -m trade_data_product run data/workspaces/baseline_demo
python -m trade_data_product run data/workspaces/baseline_demo      # repeat
python -m trade_data_product inspect data/workspaces/baseline_demo
```

Actual results:

- Run 1 succeeded: input 40, published 32, quarantined 7, excluded 1, unaccounted 0; 8 findings, 0 corrections; record reconciliation passed; candidate output reconciliation passed.
- Repeat run succeeded with a new snapshot identity; the active snapshot still held 32 canonical rows and 40 lineage rows. Two activated snapshot directories exist; the earlier one is retained unchanged as the previous successful snapshot.
- Run 3 (the workspace copy of Source B had `Trade_Price` renamed): exit code 1, failed at stage `processing` ("missing required columns: Trade_Price"); the active snapshot identity was unchanged and the status reported was "not_activated; previous snapshot preserved".
- `inspect` afterwards reported integrity verified for the preserved snapshot.
- The workspace was created with `init` from the original reference data and approved configuration; the reference data and approved configuration files are unchanged (verified by hash in tests and by `git status`).
- `data/workspaces/baseline_demo` remains in the repository working tree as demonstration evidence (untracked); its Source B copy is intentionally left in the corrupted state from run 3.

## Baseline Results

- Combined input: 40; published 32; quarantined 7; excluded 1; unaccounted 0.
- Source A: 20 input records. Quarantined `T011` (missing price) and `T014` (invalid units). Excluded: the redundant `T003` copy at ordinal 19, retaining ordinal 3.
- Source B: 20 input records. Quarantined `TX110` (missing units), `TX112` (unsupported currency `US`), both `TX113` records (unresolved conflict) and the record with a missing `Transaction_Ref`.
- Published identities and exact trade values equal the independently derived expectation for all 32 records.

Consumption (signed equals gross because no baseline trade value is negative):

| Book | Currency | Trade count | Signed traded value | Gross traded value |
|---|---|---:|---:|---:|
| `EQ_CA` | `CAD` | 6 | 63950.00 | 63950.00 |
| `EQ_EU` | `EUR` | 3 | 51097.50 | 51097.50 |
| `EQ_UK` | `GBP` | 7 | 10241.50 | 10241.50 |
| `EQ_US` | `USD` | 16 | 365904.75 | 365904.75 |

Signed versus gross, currency separation, exact high-precision sums and cancellation are covered by `test_consumption_signed_gross_currency_boundaries_and_exactness`.

## Snapshot Success and Failure Protection

Verified by executed tests:

- Repeated successful runs produce byte-identical canonical and consumption outputs and do not accumulate records; a previously activated snapshot directory remains unchanged.
- A changed input (one Source A record removed) replaces the snapshot with the current records only (39 input, 31 published).
- A failed run leaves `active_manifest.json` bytes and every activated snapshot file unchanged for: a required column missing, a malformed CSV record, changed approved configuration bytes (fingerprint mismatch), a missing required input file, simulated Stage 1 failure, simulated Stage 2 failure, simulated failure of the manifest commit, and a held writer lock. The failed stage is reported and the next successful run removes the abandoned candidate.
- A first run that fails leaves no active snapshot.
- Registry participation: marking `SOURCE_B` not required in the registry alone removes it from processing; the source configuration carries no participation property.

## Files

New: `src/trade_data_product/snapshot.py`, `workflow.py`, `cli.py`, `tests/test_m3_m4_workflow.py`.

Modified: `pipeline.py` (per-source evidence in the engine result; `process_registry` entry point; failure when no required source is registered), `publication.py` (candidate output writers), `reconciliation.py` (Stage 1 and Stage 2), `__main__.py` (CLI entry point).

Approved configuration files, approval evidence, fingerprints and reference data were not modified.

## Scope and Limitations

- Not implemented: Workflow B, onboarding CLI subcommands (`profile`, `validate`, `trial`, `register`), M5 and M6 work, and Source C. `README` is not updated.
- The legacy `main.run_product` and `pipeline.process_sources` remain for the earlier A/B tests and are not used by Workflow A.
- Activated snapshot directories are retained as evidence; no retention or deletion policy is defined or implemented.
- The writer lock is a single-writer local convention, not a distributed or concurrent-writer guarantee; stale-lock recovery applies only to a dead process on the same host.
- `execution_summary.json` inside the immutable snapshot is scoped to candidate validation and deliberately contains no final publication status. The atomic active manifest and post-commit run evidence report `publication_status: active`; a failed activation is recorded as not activated, with the previous snapshot preserved where applicable.
- Sources with `required: false` in the registry are not processed by Workflow A (existing behavior; no approved optional-source semantics exist).
- Failure tests for Stage 1, Stage 2 and the manifest commit use injected failures; other failure modes use real broken inputs.
