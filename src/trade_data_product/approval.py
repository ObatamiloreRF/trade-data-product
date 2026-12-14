"""Configuration approval evidence and SHA-256 integrity utilities."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from .json_utils import load_json_strict, load_json_strict_bytes


class ApprovalValidationError(ValueError):
    """Raised when approval evidence or configuration integrity is invalid."""


def configuration_fingerprint(path: str | Path) -> str:
    """Return SHA-256 of exact configuration file bytes."""
    config_path = Path(path)
    if not config_path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    return hashlib.sha256(config_path.read_bytes()).hexdigest()


def validate_approval_evidence(evidence: dict[str, Any]) -> list[str]:
    findings: list[str] = []

    if evidence.get("approval_status") != "approved":
        findings.append("approval_status must be approved")

    approval_context = evidence.get("approval_context")
    if not isinstance(approval_context, str) or not approval_context.strip():
        findings.append("approval_context must be a non-empty string")

    configurations = evidence.get("configurations")
    singular_fingerprint = evidence.get("configuration_fingerprint")

    if configurations is not None:
        if not isinstance(configurations, dict) or not configurations:
            findings.append("configurations must be a non-empty object")
        else:
            for source_identity, record in configurations.items():
                if not isinstance(source_identity, str) or not source_identity.strip():
                    findings.append("Approval configuration keys must be non-empty source identities")
                if not isinstance(record, dict):
                    findings.append(f"Configuration approval record for {source_identity} must be an object")
                    continue
                if not isinstance(record.get("configuration_id"), str) or not record["configuration_id"].strip():
                    findings.append(f"Missing configuration_id for {source_identity}")
                fingerprint = record.get("configuration_fingerprint")
                if not isinstance(fingerprint, str) or len(fingerprint) != 64:
                    findings.append(f"configuration_fingerprint for {source_identity} must be a 64-character SHA-256 string")
                elif any(char not in "0123456789abcdef" for char in fingerprint):
                    findings.append(f"configuration_fingerprint for {source_identity} must be lowercase hexadecimal")
    else:
        for name in ("source_identity", "configuration_id", "configuration_fingerprint"):
            if name not in evidence:
                findings.append(f"Missing approval evidence property: {name}")
        if not isinstance(singular_fingerprint, str) or len(singular_fingerprint) != 64:
            findings.append("configuration_fingerprint must be a 64-character SHA-256 string")
        elif any(char not in "0123456789abcdef" for char in singular_fingerprint):
            findings.append("configuration_fingerprint must be lowercase hexadecimal")

    human_decision = evidence.get("human_decision")
    if not isinstance(human_decision, dict):
        findings.append("human_decision must be an object")
    else:
        if human_decision.get("status") != "approved":
            findings.append("human_decision.status must be approved")
        reviewed_by = human_decision.get("reviewed_by")
        if not isinstance(reviewed_by, str) or not reviewed_by.strip():
            findings.append("human_decision.reviewed_by must be a non-empty string")
        if human_decision.get("rejection") not in (None, False, ""):
            findings.append("human_decision contains contradictory rejection evidence")

    deterministic_validation = evidence.get("deterministic_validation")
    if not isinstance(deterministic_validation, dict):
        findings.append("deterministic_validation must be an object")
    else:
        validation_status = deterministic_validation.get("status")
        if validation_status not in ("passed", "approved_baseline_verified"):
            findings.append("deterministic_validation.status must indicate passed verification")
        if deterministic_validation.get("configuration_bytes_verified") is not True:
            findings.append("deterministic_validation.configuration_bytes_verified must be true")

    return findings


def load_approval_evidence(path: str | Path) -> dict[str, Any]:
    evidence_path = Path(path)
    evidence = load_json_strict(evidence_path)
    findings = validate_approval_evidence(evidence)
    if findings:
        raise ApprovalValidationError(
            f"Invalid approval evidence {evidence_path}: " + "; ".join(findings)
        )
    return evidence


def verify_approved_configuration(
    config_path: str | Path,
    evidence_path: str | Path,
    expected_source_identity: str,
) -> dict[str, Any]:
    """Read configuration and evidence once, fingerprint and parse the same configuration bytes, and return verified config."""
    config_path = Path(config_path)
    evidence_path = Path(evidence_path)

    evidence = load_json_strict(evidence_path)
    evidence_findings = validate_approval_evidence(evidence)
    if evidence_findings:
        raise ApprovalValidationError(
            f"Invalid approval evidence {evidence_path}: " + "; ".join(evidence_findings)
        )

    try:
        config_raw = config_path.read_bytes()
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Configuration file not found: {config_path}") from exc

    actual_fingerprint = hashlib.sha256(config_raw).hexdigest()

    configurations = evidence.get("configurations")
    if configurations is not None:
        record = configurations.get(expected_source_identity)
        if not isinstance(record, dict):
            raise ApprovalValidationError("Approval evidence has no record for the registry source identity")
        approved_fingerprint = record["configuration_fingerprint"]
        approved_configuration_id = record["configuration_id"]
    else:
        if evidence.get("source_identity") != expected_source_identity:
            raise ApprovalValidationError("Approval evidence source identity does not match the registry")
        approved_fingerprint = evidence["configuration_fingerprint"]
        approved_configuration_id = evidence["configuration_id"]

    if approved_fingerprint != actual_fingerprint:
        raise ApprovalValidationError("Configuration fingerprint mismatch: approved bytes differ from current configuration bytes")

    from .registry import load_source_config_bytes

    config = load_source_config_bytes(config_raw, source_label=str(config_path))
    if config["source_identity"] != expected_source_identity:
        raise ApprovalValidationError("Source configuration identity does not match the registry")
    if approved_configuration_id != config["configuration_id"]:
        raise ApprovalValidationError("Approval evidence configuration identity does not match configuration")

    return {
        "source_identity": expected_source_identity,
        "configuration_id": config["configuration_id"],
        "configuration_fingerprint": actual_fingerprint,
        "approval_status": evidence["approval_status"],
        "verified_config": config,
    }
