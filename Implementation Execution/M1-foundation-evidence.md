# M1 — Foundation Implementation Evidence

## Execution

- Actual pytest command: `python -m pytest -q`
- Actual result: 45 tests passed.
- Pylance diagnostics: no errors found in modified source and test files.

## M1 Corrections Verified

- Workspace initialization copies both original 20-record datasets and both approved source configurations.
- Workspace initialization copies baseline approval evidence and creates a workspace-relative registry.
- Missing baseline templates cause controlled failure.
- Existing workspaces are preserved; existing non-empty workspaces are rejected rather than overwritten.
- Two independently initialized temporary workspaces both loaded registries containing SOURCE_A and SOURCE_B.
- Both workspaces contained 20 Source A records and 20 Source B records.
- Modification in one workspace did not affect the second workspace or original reference dataset.
- Duplicate and nonstandard JSON constants are rejected in file and byte loaders.
- Configuration bytes are fingerprinted and parsed from the same bytes for approval verification.
- Known Source A and Source B SHA-256 fingerprints were verified.
- Approval evidence semantics reject missing, contradictory, rejected or failed approval and validation states.
- Source configuration validation rejects duplicate/empty required columns, missing or extra mappings, unsupported transformations and shared-rule overrides.
- Registry validation verifies registry version, required participation, source identity consistency and approval evidence.

## M1 Scope

No M2 transformation, reconciliation, publication, Workflow B registration or Source C implementation occurred.
