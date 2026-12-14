# QE-D001 Retest Record

**Disposition: PASS for the verified scope.** This record combines preserved run artifacts, a fresh independent check, and a retrospective summary from the local Copilot session history. The historical session summary is not a raw terminal log.

## Defect and correction

- Initial A/B snapshot `snap-20261214T060119108349Z-848bb674` was activated successfully, but its immutable [execution summary](pre_fix_snapshot/execution_summary.json) reported `publication_status: validated_for_activation` and omitted activation from `pipeline_stage_status`. The post-commit run record showed activation passed. The snapshot summary therefore described a pre-activation candidate after publication had already completed.
- The correction makes the immutable snapshot summary explicitly candidate-validation scoped and leaves final activation status to the active manifest and post-commit run evidence. The corrected [A/B snapshot summary](../baseline_ab_corrected/snapshot/execution_summary.json) demonstrates this distinction.
- A recorded injected manifest-commit failure at `snap-20261214T061018485522Z-96b66bd5` is preserved in the [failure run record](failure_run/run.json); it reports activation failure and preservation of the prior successful snapshot.

## Independent retest performed for this package

- The standard-library-only verifier checks the preserved pre-fix discrepancy, corrected summary semantics, final active-manifest/run agreement, snapshot hashes and read-only files, and the failed-activation record.
- Focused activation/baseline regressions: **3 passed**.
- Full current suite: **150 passed**. See [test execution summary](../test_execution_summary.md).

## Historical evidence provenance and limitation

The original independent QE report, correction summary, and retest recommendation are in local Copilot session `17e06301-8b49-480d-aa0e-52762dc42e56`, turns 43–45 (2026-12-14 06:02–06:10 UTC). The initial report identified the discrepancy; the subsequent correction note reported 49 focused M3/M4 tests and 150 full-suite tests; the independent retest reported three focused tests and 150 full-suite tests passing. The original turn summaries are retrospective evidence, not raw test logs. The current package separately records the focused and full suite rerun executed for this QE package.
