# Final Independent QE Package

**QE date:** 2026-12-14  
**Recommendation:** Accept the verified prototype for the official A/B submission scope, subject to human review and acceptance. SOURCE_C is evidence of isolated extensibility only; it is not part of the official master trade dataset or product registry.

## QE strategy and acceptance coverage

Expected A/B/C results were independently reconstructed from the original CSVs using only Python standard-library CSV/JSON parsing and `Decimal`, with approved mappings and disposition rules. The verifier does not import product processing code. It compares all canonical rows and exact decimal values, row dispositions and raw lineage, quality-rule counts, currency-safe consumption, trial outputs, approval/input/configuration hashes, reconciliation results, and active snapshot hashes. It also compares final A/B records and lineage against the pre-SOURCE_C baseline.

The 38-check run passed. The acceptance criteria are approved prototype criteria and their source statuses were not edited; QE results below report observed coverage, not changes to those statuses.

| Acceptance criteria | QE result and evidence |
|---|---|
| PAC-1–4, PAC-9–10, PAC-25 | **Pass.** A/B/C source identities and mapped canonical attributes independently matched; exact canonical schema uses `units`. Venue is intentionally noncanonical and verified in lineage. |
| PAC-5–6, PAC-14–18, PAC-22–23 | **Pass.** Independent row dispositions, duplicate/conflict precedence, quality findings, signed/fractional units, unsupported currency and both reconciliations matched. |
| PAC-7–8 | **Pass.** Exact `units * price` and independently aggregated trade count, signed value and gross value matched by book/currency. |
| PAC-11, PAC-20 | **Pass for the actual demonstration.** SOURCE_C was profiled, proposed, validated, trialed, human-approved and registered in the isolated QE workspace; the approved fingerprint was used by Workflow A. |
| PAC-12–13 | **Pass for the local prototype.** The documented local test suite ran successfully; recurring processing required no live AI service or credentials. |
| PAC-19, PAC-24 | **Pass for verified scenarios.** A/B canonical rows, consumption and lineage are unchanged in the final A/B/C snapshot; activation-failure protection and repeatability are covered by existing regression tests and preserved QE evidence. |
| PAC-21, PAC-26 | **Pass for verified scenarios.** The full suite passed; compatible SOURCE_C configuration ran without hard-coded SOURCE_C or SOURCE_C-column references in production Python. |

## A/B baseline and final A/B/C results

| Scope | Input | Published | Quarantined | Excluded | Unaccounted |
|---|---:|---:|---:|---:|---:|
| Independently expected and actual A/B baseline | 40 | 32 | 7 | 1 | 0 |
| Independently expected and actual SOURCE_C trial | 20 | 9 | 10 | 1 | 0 |
| Actual final A/B/C active snapshot | 60 | 41 | 17 | 2 | 0 |

All 32 A/B canonical identities and values and all 40 A/B lineage rows matched the corrected pre-C baseline. Across the final snapshot, all 60 original source rows, physical positions, raw values and final dispositions matched independent reconstruction. Venue appears in all 20 SOURCE_C lineage records and not in canonical output. Published Source C includes one negative and three fractional units; both high-precision execution rates were preserved without rounding. The `EU` currency row was quarantined; it was not converted to EUR. The invalid C014 repeated-identifier group was quarantined; the normalized equivalent C007 copy was excluded with its valid representative retained.

Final active consumption matched independent exact-decimal aggregation:

| Book | Currency | Trades | Signed traded value | Gross traded value |
|---|---|---:|---:|---:|
| EQ_CA | CAD | 7 | 64792.100 | 64792.100 |
| EQ_EU | EUR | 4 | 51683.8000 | 51683.8000 |
| EQ_UK | GBP | 8 | 10401.50 | 10401.50 |
| EQ_US | USD | 22 | 371121.25000000000000006 | 381121.25000000000000006 |

Both reconciliation stages passed all 15 reported checks. The final run record and active manifest identify the same active snapshot; all eight manifest-listed snapshot files match their SHA-256 hashes and are read-only.

Detailed independently derived identities, counts and checks are in [independent verification results](evidence/independent_verification.json), reproducible with [verify_final_outputs.py](verify_final_outputs.py). Preserved actual outputs include the [final Workflow A run](evidence/workflow_a_final/run.json), [active snapshot canonical trades](evidence/workflow_a_final/snapshot/canonical_trades.csv), [corrected A/B baseline run](evidence/baseline_ab_corrected/run.json), and [A/B baseline canonical trades](evidence/baseline_ab_corrected/snapshot/canonical_trades.csv).

## QE-D001 defect and retest

The initial A/B run activated successfully but its snapshot [execution summary](evidence/qe_d001/pre_fix_snapshot/execution_summary.json) said `validated_for_activation` and omitted activation status. The defect and correction were independently retested: the corrected [A/B snapshot summary](evidence/baseline_ab_corrected/snapshot/execution_summary.json) is scoped to candidate validation, while the active manifest and post-commit run record report `active`. The preserved [injected activation-failure record](evidence/qe_d001/failure_run/run.json) reports failure and previous-snapshot preservation. Three focused tests and the current full suite passed. See the [QE-D001 retest record](evidence/qe_d001/retest_record.md), including the provenance/limits of historical session summaries.

## Actual AI-assisted SOURCE_C onboarding

The synthetic 20-row SOURCE_C dataset was processed through the reusable onboarding prompt. The structured recommendation records the mappings, rationales and five human-confirmed clarifications. Validation and the isolated trial passed; the human reviewer Tami approved and registered the exact proposed configuration (SHA-256 69511c3ae3ed539682c2b76930280bba729b0820744860c92c9e18231f3610f5) in the temporary QE workspace at 2026-12-14 06:28:58 UTC. The final Workflow A run used those approved bytes. Preserved evidence includes the [synthetic original input](evidence/onboarding/source_c/source_c_original.csv), [registered input copy](evidence/onboarding/source_c/source_c_operational.csv), [profile](evidence/onboarding/source_c/profile.json), [recommendation](evidence/onboarding/source_c/recommendation.json), [proposed configuration](evidence/onboarding/source_c/proposed_configuration.json), [approved configuration](evidence/onboarding/source_c/approved_configuration.json), [validation](evidence/onboarding/source_c/validation.json), [trial](evidence/onboarding/source_c/trial.json), and [human approval](evidence/onboarding/source_c/approval.json).

**Benefit observed:** Copilot assisted in interpreting a new schema, proposing supported mappings, and making rationale and uncertainty reviewable; a human clarified and approved the semantics, and deterministic validation/trial/runtime processing executed them. **Limits:** this is one synthetic extensibility demonstration, not production evidence; the product does not use AI at runtime; no accuracy or productivity improvement was measured; `generated_by` metadata is not independently authenticated by the product.

## Official submission scope

The main repository [registry](evidence/official_scope/registry.json) contains only SOURCE_A and SOURCE_B. During final submission preparation the stale legacy prototype files in the root output folder were replaced with a fresh A/B-only Workflow A snapshot; the copies in [official_scope](evidence/official_scope/canonical_trades.csv) ([consumption](evidence/official_scope/consumption_book_currency.csv)) are those official A/B deliverables, and the verifier independently reconciles the full root output folder to the original A and B CSVs. SOURCE_C configuration, approval and operational files were not added to the main product registry or root outputs. Only selected, clearly labeled QE evidence was copied; the temporary A/B/C operational workspace was not copied into the product.

## Test execution and limitations

Fresh execution on 2026-12-14: **3 focused activation/baseline tests passed; full suite 150 passed**. See [test execution summary](evidence/test_execution_summary.md). The package does not preserve raw pytest stdout. Main product requirements remain prototype-approved; this QE package recommends acceptance only for the verified prototype scope and does not itself constitute human acceptance. No source-specific production code, approved upstream configuration, reference data or Git state was changed for this package.
