"""M2 shared source processing, quality and disposition pipeline."""

from __future__ import annotations

import hashlib
from pathlib import Path

from .adapters import read_source_csv
from .approval import verify_approved_configuration
from .profiling import profile_source_csv
from .quality import evaluate_duplicates, evaluate_record, make_finding
from .registry import load_registry
from .transformation import transform_source_record


def _finding_metadata(finding: dict[str, object], candidate: dict[str, object], disposition: str) -> dict[str, object]:
    finding.update({
        "source_file": candidate.get("__source_file"),
        "source_ordinal": candidate.get("__source_ordinal"),
        "source_physical_start_line": candidate.get("__source_physical_start_line"),
        "source_physical_line": candidate.get("__source_physical_line"),
        "normalized_values": candidate.get("__normalized_values", {}),
        "final_disposition": disposition,
    })
    return finding


def _conflict_finding(candidate: dict[str, object]) -> dict[str, object]:
    finding = make_finding(
        str(candidate["source_system"]), candidate.get("__source_row"), str(candidate.get("trade_id") or ""),
        "DQ-CONFLICT", "trade_id", "unresolved_source_local_identifier_conflict",
        candidate.get("__original_values", {}).get("trade_id") if isinstance(candidate.get("__original_values"), dict) else None,
        disposition="Quarantined",
    )
    finding["severity"] = "high"
    finding["investigation_status"] = "unresolved"
    finding["group_association"] = (str(candidate["source_system"]), str(candidate.get("trade_id") or ""))
    return _finding_metadata(finding, candidate, "Quarantined")


def _duplicate_finding(candidate: dict[str, object], representative: dict[str, object]) -> dict[str, object]:
    finding = make_finding(
        str(candidate["source_system"]), candidate.get("__source_row"), str(candidate.get("trade_id") or ""),
        "DQ-DUPLICATE", "trade_id", "valid_equivalent_duplicate_excluded",
        candidate.get("__original_values", {}).get("trade_id") if isinstance(candidate.get("__original_values"), dict) else None,
        disposition="Excluded",
    )
    finding.update({
        "severity": "medium",
        "investigation_status": "resolved",
        "group_association": (str(candidate["source_system"]), str(candidate.get("trade_id") or "")),
        "representative_source_file": representative.get("__source_file"),
        "representative_source_ordinal": representative.get("__source_ordinal"),
        "representative_source_physical_line": representative.get("__source_physical_line"),
    })
    return _finding_metadata(finding, candidate, "Excluded")


def _process_source_specs(source_specs: list[tuple[str, str | Path, str | Path, str | Path]]) -> dict[str, object]:
    loaded = []
    for source_identity, source_path, config_path, evidence_path in source_specs:
        verified = verify_approved_configuration(config_path, evidence_path, source_identity)
        loaded.append((source_identity, source_path, verified["verified_config"], verified["configuration_id"], verified["configuration_fingerprint"]))
    return process_loaded_sources(loaded)


def process_loaded_sources(loaded: list[tuple[str, str | Path, dict[str, object], str, str]]) -> dict[str, object]:
    """Run the shared engine on (identity, input path, configuration, configuration id, fingerprint) tuples."""
    source_records: list[dict[str, object]] = []
    verified_configs: dict[str, dict[str, object]] = {}
    sources: dict[str, dict[str, object]] = {}

    for source_identity, source_path, source_config, configuration_id, fingerprint in loaded:
        required_columns = source_config["structure"]["required_columns"]
        profile = profile_source_csv(source_path, required_columns)
        verified_configs[source_identity] = source_config
        sources[source_identity] = {
            "input_file": str(source_path),
            "input_sha256": hashlib.sha256(Path(source_path).read_bytes()).hexdigest(),
            "record_count": profile["record_count"],
            "configuration_id": configuration_id,
            "configuration_fingerprint": fingerprint,
        }
        source_records.extend(read_source_csv(source_path, source_identity, required_columns))

    candidates = [transform_source_record(record, verified_configs[str(record["source_system"])]) for record in source_records]

    findings: list[dict[str, object]] = []
    candidate_findings: dict[int, list[dict[str, object]]] = {}
    provisional: dict[int, str] = {}
    for index, candidate in enumerate(candidates):
        record_findings, disposition = evaluate_record(candidate)
        candidate_findings[index] = record_findings
        findings.extend(record_findings)
        provisional[index] = disposition

    duplicate_decisions = evaluate_duplicates(candidates)
    published: list[dict[str, object]] = []
    quarantined: list[dict[str, object]] = []
    excluded: list[dict[str, object]] = []

    for index, candidate in enumerate(candidates):
        key = (str(candidate["source_system"]), str(candidate["trade_id"] or ""))
        duplicate = duplicate_decisions.get(key) if key[1] else None
        final_disposition = provisional[index]

        if duplicate and duplicate["disposition"] == "conflicting_duplicate":
            final_disposition = "Quarantined"
            findings.append(_conflict_finding(candidate))
        elif duplicate and duplicate["disposition"] == "exact_duplicate":
            representative = duplicate["representative"]
            if candidate is representative:
                final_disposition = "Published" if provisional[index] == "Published" else "Quarantined"
            elif provisional[index] == "Published":
                final_disposition = "Excluded"
                findings.append(_duplicate_finding(candidate, representative))
            else:
                final_disposition = "Quarantined"

        for finding in candidate_findings[index]:
            _finding_metadata(finding, candidate, final_disposition)
        candidate["__final_disposition"] = final_disposition

        if final_disposition == "Published":
            published.append(candidate)
        elif final_disposition == "Excluded":
            excluded.append(candidate)
        else:
            quarantined.append(candidate)

    return {
        "published": published,
        "quarantined": quarantined,
        "excluded": excluded,
        "findings": findings,
        "input_count": len(candidates),
        "verified_configs": verified_configs,
        "sources": sources,
    }


def process_registry(registry: dict[str, object], base_dir: str | Path) -> dict[str, object]:
    """Process every required approved registry source relative to the workspace base directory."""
    base_dir = Path(base_dir)
    specs: list[tuple[str, str | Path, str | Path, str | Path]] = []

    for source_identity, entry in registry["sources"].items():
        if entry.get("operational_status") != "approved" or not entry.get("required", False):
            continue
        specs.append((
            source_identity,
            base_dir / str(entry["input_file"]),
            base_dir / str(entry["configuration_file"]),
            base_dir / str(entry["approval_evidence_file"]),
        ))

    if not specs:
        raise ValueError("Registry contains no required approved sources")
    return _process_source_specs(specs)


def process_registry_sources(registry_path: str | Path = "config/registry.json") -> dict[str, object]:
    registry_path = Path(registry_path)
    return process_registry(load_registry(registry_path), registry_path.parent.parent)


def process_sources(source_a: str, source_b: str) -> dict[str, object]:
    """Temporary A/B wrapper delegating to the shared verified-config engine; replaced by M4 orchestration."""
    root = Path.cwd()
    specs = [
        ("SOURCE_A", source_a, root / "config/approved/source_a.json", root / "evidence/approvals/a_b_baseline.json"),
        ("SOURCE_B", source_b, root / "config/approved/source_b.json", root / "evidence/approvals/a_b_baseline.json"),
    ]
    return _process_source_specs(specs)
