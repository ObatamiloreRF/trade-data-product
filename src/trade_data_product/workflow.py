"""Workflow A: recurring processing from the operational registry to an activated snapshot."""

from __future__ import annotations

import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from .pipeline import process_registry
from .publication import write_candidate_outputs, file_sha256
from .reconciliation import reconcile_stage1, reconcile_stage2
from .registry import load_registry
from .snapshot import (
    activate_snapshot, cleanup_candidates, new_snapshot_id, read_active_manifest,
    stage_candidate, write_candidate_manifest, writer_lock,
)


class ReconciliationFailure(RuntimeError):
    """Raised when a reconciliation stage does not pass; nothing is activated."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _read_consumption(directory: Path) -> list[dict[str, str]]:
    with (directory / "consumption_book_currency.csv").open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _record_run(workspace: Path, report: dict[str, object]) -> None:
    directory = workspace / "evidence" / "runs"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"{report['snapshot_id']}.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def run_workflow_a(workspace: str | Path) -> dict[str, object]:
    """Execute Workflow A for one operational workspace and report the outcome without raising."""
    workspace = Path(workspace)
    snapshot_id = new_snapshot_id()
    report: dict[str, object] = {
        "workflow": "A", "snapshot_id": snapshot_id, "status": "failed", "failed_stage": None, "error": None,
        "stages": {}, "started_utc": _utc_now(),
    }
    if not workspace.is_dir():
        report.update(failed_stage="workspace", error=f"Workspace not found: {workspace}")
        return report

    stages: dict[str, str] = report["stages"]
    previous = read_active_manifest(workspace)
    report["previous_active_snapshot_id"] = previous["snapshot_id"] if previous else None
    current = "lock"
    try:
        with writer_lock(workspace):
            report["abandoned_candidates_removed"] = cleanup_candidates(workspace)

            current = "registry"
            registry = load_registry(workspace / "config" / "registry.json")
            stages[current] = "passed"

            current = "processing"
            processed = process_registry(registry, workspace)
            stages[current] = "passed"

            current = "reconciliation_stage1"
            stage1 = reconcile_stage1(processed)
            report["stage1"] = stage1["status"]
            if stage1["status"] != "passed":
                raise ReconciliationFailure("Record reconciliation failed: " + json.dumps(
                    [check for check in stage1["checks"] if check["status"] == "failed"]))
            stages[current] = "passed"

            current = "candidate_generation"
            candidate = stage_candidate(workspace, snapshot_id)
            file_hashes = write_candidate_outputs(processed, snapshot_id, candidate, workspace)
            stages[current] = "passed"

            current = "reconciliation_stage2"
            stage2 = reconcile_stage2(candidate, snapshot_id, processed, file_hashes)
            report["stage2"] = stage2["status"]
            if stage2["status"] != "passed":
                raise ReconciliationFailure("Candidate output reconciliation failed: " + json.dumps(
                    [check for check in stage2["checks"] if check["status"] == "failed"]))
            stages[current] = "passed"

            current = "snapshot_manifest"
            summary = {
                "snapshot_id": snapshot_id,
                "generated_utc": _utc_now(),
                "sources": {
                    source: {
                        "input_file": os.path.relpath(str(info["input_file"]), str(workspace)).replace(os.sep, "/"),
                        "input_sha256": info["input_sha256"],
                        "record_count": info["record_count"],
                        "configuration_id": info["configuration_id"],
                        "configuration_fingerprint": info["configuration_fingerprint"],
                    } for source, info in processed["sources"].items()
                },
                "input_count": stage1["input_count"],
                "published_count": stage1["published_count"],
                "quarantined_count": stage1["quarantined_count"],
                "excluded_count": stage1["excluded_count"],
                "unaccounted_count": stage1["unaccounted_count"],
                "disposition_reconciliation_status": stage1["status"],
                "finding_count": len(processed["findings"]),
                "correction_count": 0,
                "candidate_validation_status": stage2["status"],
                "pipeline_stage_status": dict(stages),
                "summary_scope": "candidate_validation_before_activation",
            }
            (candidate / "reconciliation.json").write_text(
                json.dumps({"snapshot_id": snapshot_id, "stage1": stage1, "stage2": stage2}, indent=2) + "\n", encoding="utf-8")
            (candidate / "execution_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
            write_candidate_manifest(candidate, snapshot_id, summary)
            stages[current] = "passed"

            current = "activation"
            active = activate_snapshot(workspace, snapshot_id)
            stages[current] = "passed"

        report.update(
            status="success", failed_stage=None,
            active_snapshot_id=active["snapshot_id"], snapshot_directory=active["snapshot_directory"],
            publication_status=active["summary"]["publication_status"],
            summary=active["summary"],
            consumption=_read_consumption(workspace / active["snapshot_directory"]),
        )
    except Exception as exc:  # pipeline boundary: any failure must be reported with its stage and leave the active snapshot untouched
        stages[current] = "failed"
        current_active = read_active_manifest(workspace)
        report.update(
            failed_stage=current, error=f"{type(exc).__name__}: {exc}",
            active_snapshot_id=current_active["snapshot_id"] if current_active else None,
            publication_status="not_activated; previous snapshot preserved" if current_active else "not_activated",
        )

    report["finished_utc"] = _utc_now()
    try:
        _record_run(workspace, report)
    except OSError:
        pass
    return report


def inspect_workspace(workspace: str | Path) -> dict[str, object]:
    """Resolve the active manifest once and read every output from that single snapshot."""
    workspace = Path(workspace)
    manifest = read_active_manifest(workspace)
    if manifest is None:
        raise FileNotFoundError(f"No active snapshot in workspace: {workspace}")
    directory = workspace / str(manifest["snapshot_directory"])
    mismatched = [name for name, digest in manifest["files"].items() if file_sha256(directory / name) != digest]
    return {
        "active_snapshot_id": manifest["snapshot_id"],
        "snapshot_directory": manifest["snapshot_directory"],
        "activated_utc": manifest["activated_utc"],
        "integrity": "verified" if not mismatched else "mismatch: " + ", ".join(mismatched),
        "files": sorted(manifest["files"]),
        "summary": manifest["summary"],
        "consumption": _read_consumption(directory),
    }
