"""Workspace initialization foundations for clean baseline and evidence-preserving states."""

from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

from .approval import verify_approved_configuration
from .registry import load_registry


class WorkspaceInitializationError(ValueError):
    """Raised when a workspace cannot be initialized safely."""


def initialize_workspace(workspace_path: str | Path, template_root: str | Path | None = None) -> dict[str, object]:
    workspace = Path(workspace_path)
    existed = workspace.exists()

    if existed:
        if not workspace.is_dir():
            raise WorkspaceInitializationError(f"Workspace path is not a directory: {workspace}")
        if any(workspace.iterdir()):
            raise WorkspaceInitializationError(f"Refusing to overwrite existing workspace: {workspace}")
    else:
        workspace.mkdir(parents=True, exist_ok=False)

    template = Path(template_root) if template_root is not None else Path.cwd()
    required_templates = (
        template / "reference/source_data/source_a.csv",
        template / "reference/source_data/source_b.csv",
        template / "config/approved/source_a.json",
        template / "config/approved/source_b.json",
        template / "evidence/approvals/a_b_baseline.json",
    )
    missing = [str(path) for path in required_templates if not path.is_file()]
    if missing:
        if not existed:
            workspace.rmdir()
        raise WorkspaceInitializationError("Missing baseline templates: " + ", ".join(missing))

    subdirectories = (
        "data/operational", "data/onboarding", "config/approved", "config/proposed",
        "evidence/ai", "evidence/approvals", "evidence/trials", "evidence/quality_engineering",
        "snapshots/candidates", "snapshots/activated",
    )
    for relative in subdirectories:
        (workspace / relative).mkdir(parents=True, exist_ok=True)

    shutil.copy2(required_templates[0], workspace / "data/operational/source_a.csv")
    shutil.copy2(required_templates[1], workspace / "data/operational/source_b.csv")
    shutil.copy2(required_templates[2], workspace / "config/approved/source_a.json")
    shutil.copy2(required_templates[3], workspace / "config/approved/source_b.json")
    shutil.copy2(required_templates[4], workspace / "evidence/approvals/a_b_baseline.json")

    registry = {
        "registry_version": "1",
        "sources": {
            "SOURCE_A": {
                "source_identity": "SOURCE_A",
                "input_file": "data/operational/source_a.csv",
                "required": True,
                "configuration_file": "config/approved/source_a.json",
                "approval_evidence_file": "evidence/approvals/a_b_baseline.json",
                "operational_status": "approved",
            },
            "SOURCE_B": {
                "source_identity": "SOURCE_B",
                "input_file": "data/operational/source_b.csv",
                "required": True,
                "configuration_file": "config/approved/source_b.json",
                "approval_evidence_file": "evidence/approvals/a_b_baseline.json",
                "operational_status": "approved",
            },
        },
    }
    (workspace / "config").mkdir(parents=True, exist_ok=True)
    (workspace / "config/registry.json").write_text(json.dumps(registry, indent=2) + "\n", encoding="utf-8")

    loaded_registry = load_registry(workspace / "config/registry.json")
    a_result = verify_approved_configuration(workspace / "config/approved/source_a.json", workspace / "evidence/approvals/a_b_baseline.json", "SOURCE_A")
    b_result = verify_approved_configuration(workspace / "config/approved/source_b.json", workspace / "evidence/approvals/a_b_baseline.json", "SOURCE_B")

    def count_records(path: Path) -> int:
        with path.open("r", encoding="utf-8", newline="") as handle:
            return sum(1 for _ in csv.DictReader(handle))

    return {
        "workspace": str(workspace),
        "initialized": True,
        "existing_workspace_preserved": True,
        "registry": loaded_registry,
        "source_record_counts": {
            "SOURCE_A": count_records(workspace / "data/operational/source_a.csv"),
            "SOURCE_B": count_records(workspace / "data/operational/source_b.csv"),
        },
        "verified_approvals": {"SOURCE_A": a_result, "SOURCE_B": b_result},
    }
