# Test Execution Summary

Executed from the repository root on 2026-12-14 with the selected Python 3.13.14 environment and pytest 9.2.0.

1. Focused QE-D001 publication-status, activation-failure protection, and A/B baseline identity tests in [test_m3_m4_workflow.py](../../tests/test_m3_m4_workflow.py), selected by the `publication_status_is_finalized`, `reconciliation_and_publication_failures`, and `workflow_a_baseline_identities` test names.
   - Actual result: **3 passed, 46 deselected**.
2. Full suite:
   - Command: `python -m pytest -o addopts=''`
   - Actual result: **150 passed**.

These are fresh executions for this QE package. The package does not claim that the concise record is a raw stdout capture.
