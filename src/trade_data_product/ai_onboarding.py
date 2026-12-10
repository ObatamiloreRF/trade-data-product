"""AI-assisted source-onboarding proposal workflow.

This module records proposals and separates them from approved runtime configuration.
It does not call an external AI service or promote proposals automatically.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .mappings import validate_mapping_config


def validate_mapping_proposal(proposal: dict[str, Any]) -> list[str]:
    """Perform deterministic structural validation on a mapping proposal."""
    findings: list[str] = []

    if proposal.get("status") not in {"proposed", "modified", "rejected", "approved"}:
        findings.append("Proposal status is missing or unsupported")

    if "proposal_id" not in proposal:
        findings.append("Proposal must contain a proposal_id")

    mappings = proposal.get("mappings")
    if not isinstance(mappings, dict):
        findings.append("Proposal must contain mappings")
        return findings

    structural = validate_mapping_config({**proposal, "status": "approved"})
    findings.extend(structural)
    return findings


def save_proposal(path: str | Path, proposal: dict[str, Any]) -> None:
    findings = validate_mapping_proposal(proposal)
    if findings:
        raise ValueError("Invalid mapping proposal: " + "; ".join(findings))

    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(proposal, indent=2) + "\n", encoding="utf-8")


def load_proposal(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        proposal = json.load(handle)

    findings = validate_mapping_proposal(proposal)
    if findings:
        raise ValueError("Invalid mapping proposal: " + "; ".join(findings))
    return proposal
