"""Lightweight source registry and approved source configuration loading."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .json_utils import load_json_strict, load_json_strict_bytes


CANONICAL_TARGETS = (
    "trade_id",
    "source_system",
    "book",
    "instrument",
    "units",
    "price",
    "currency",
    "trade_value",
)

MAPPED_CANONICAL_TARGETS = {
    "trade_id",
    "book",
    "instrument",
    "units",
    "price",
    "currency",
}

SUPPORTED_TRANSFORMATIONS = {
    "trim_outer_whitespace",
    "uppercase_currency",
    "validate_supported_currency",
    "parse_exact_decimal",
}


class RegistryValidationError(ValueError):
    """Raised when a source registry or source configuration is invalid."""


def validate_source_config(config: dict[str, Any]) -> list[str]:
    """Validate the complete M1 source configuration contract."""
    findings: list[str] = []

    allowed_top = {"source_identity", "configuration_id", "configuration_version", "required_source", "structure", "mappings", "supported_validation_rules", "derived_fields"}
    findings += [f"Unsupported source configuration property: {name}" for name in sorted(set(config) - allowed_top)]

    for name in ("source_identity", "configuration_id", "configuration_version"):
        if not isinstance(config.get(name), str) or not config[name].strip():
            findings.append(f"Missing or invalid source configuration property: {name}")

    if not isinstance(config.get("required_source"), bool):
        findings.append("required_source must be a boolean")

    structure = config.get("structure")
    required_columns: list[str] = []
    if not isinstance(structure, dict):
        findings.append("Source configuration structure must be an object")
    else:
        if set(structure) != {"required_columns"}:
            findings.append("Unsupported or missing structure properties")
        required_columns = structure.get("required_columns")
        if not isinstance(required_columns, list) or not required_columns:
            findings.append("Source configuration required_columns must be a non-empty list")
        elif any(not isinstance(name, str) or not name.strip() for name in required_columns):
            findings.append("Source configuration required_columns must contain only non-empty strings")
        elif len(required_columns) != len(set(required_columns)):
            findings.append("Source configuration required_columns must be unique")

    mappings = config.get("mappings")
    if not isinstance(mappings, dict) or not mappings:
        return findings + ["Source configuration mappings must be a non-empty object"]

    targets: list[str] = []
    for source_field, mapping in mappings.items():
        if not isinstance(source_field, str) or not source_field.strip():
            findings.append("Mapping source field names must be non-empty strings")
            continue
        if not isinstance(mapping, dict):
            findings.append(f"Mapping for {source_field} must be an object")
            continue
        if set(mapping) != {"target", "transformations"}:
            findings.append(f"Invalid mapping properties for {source_field}")

        target = mapping.get("target")
        transformations = mapping.get("transformations")
        if not isinstance(target, str) or target not in MAPPED_CANONICAL_TARGETS:
            findings.append(f"Unsupported or missing canonical target for {source_field}")
        else:
            targets.append(target)

        if not isinstance(transformations, list):
            findings.append(f"Transformations for {source_field} must be a list")
        else:
            expected_sequences = {
                "trade_id": ["trim_outer_whitespace"],
                "book": ["trim_outer_whitespace"],
                "instrument": ["trim_outer_whitespace"],
                "units": ["parse_exact_decimal"],
                "price": ["parse_exact_decimal"],
                "currency": ["trim_outer_whitespace", "uppercase_currency", "validate_supported_currency"],
            }
            if isinstance(target, str) and target in expected_sequences:
                if transformations != expected_sequences[target]:
                    findings.append(f"Invalid transformation sequence for {target}")
            for transformation in transformations:
                if not isinstance(transformation, str) or transformation not in SUPPORTED_TRANSFORMATIONS:
                    findings.append(f"Unsupported transformation for {source_field}: {transformation}")

    if isinstance(required_columns, list):
        mapped_columns = list(mappings.keys())
        missing_mappings = sorted(set(required_columns) - set(mapped_columns))
        extra_mappings = sorted(set(mapped_columns) - set(required_columns))
        if missing_mappings:
            findings.append("Required source columns missing mappings: " + ", ".join(missing_mappings))
        if extra_mappings:
            findings.append("Mapped source columns not declared required: " + ", ".join(extra_mappings))

    missing_targets = sorted(MAPPED_CANONICAL_TARGETS - set(targets))
    if missing_targets:
        findings.append("Missing required mappings: " + ", ".join(missing_targets))

    duplicate_targets = sorted({target for target in targets if targets.count(target) > 1})
    if duplicate_targets:
        findings.append("Duplicate canonical targets: " + ", ".join(duplicate_targets))

    derived_fields = config.get("derived_fields")
    if not isinstance(derived_fields, dict):
        findings.append("derived_fields must be an object")
    else:
        if set(derived_fields) != {"source_system", "trade_value"}:
            findings.append("derived_fields must contain only source_system and trade_value")
        if derived_fields.get("source_system") != config.get("source_identity"):
            findings.append("derived_fields.source_system must match source_identity")
        if derived_fields.get("trade_value") != "units * price":
            findings.append("derived_fields.trade_value must be units * price")

    supported_validation_rules = config.get("supported_validation_rules")
    if not isinstance(supported_validation_rules, dict):
        findings.append("supported_validation_rules must be an object")
    else:
        if set(supported_validation_rules) != {"supported_currencies"}:
            findings.append("supported_validation_rules may contain only supported_currencies")
        currencies = supported_validation_rules.get("supported_currencies")
        if not isinstance(currencies, list) or currencies != ["USD", "CAD", "GBP", "EUR"]:
            findings.append("supported_currencies must be exactly USD, CAD, GBP and EUR")

    return findings


def load_source_config(path: str | Path) -> dict[str, Any]:
    config_path = Path(path)
    config = load_json_strict(config_path)
    findings = validate_source_config(config)
    if findings:
        raise RegistryValidationError(
            f"Invalid source configuration {config_path}: " + "; ".join(findings)
        )
    return config


def load_source_config_bytes(raw: bytes, source_label: str = "configuration") -> dict[str, Any]:
    config = load_json_strict_bytes(raw)
    findings = validate_source_config(config)
    if findings:
        raise RegistryValidationError(f"Invalid source configuration {source_label}: " + "; ".join(findings))
    return config


def validate_registry(registry: dict[str, Any], base_dir: str | Path) -> list[str]:
    base = Path(base_dir)
    findings: list[str] = []

    if set(registry) != {"registry_version", "sources"}:
        findings.append("Registry may contain only registry_version and sources")

    registry_version = registry.get("registry_version")
    if not isinstance(registry_version, str) or not registry_version.strip():
        findings.append("registry_version must be a non-empty string")

    sources = registry.get("sources")
    if not isinstance(sources, dict) or not sources:
        findings.append("Source registry sources must be a non-empty object")
        return findings

    seen: set[str] = set()
    for registry_name, entry in sources.items():
        if not isinstance(registry_name, str) or not registry_name.strip():
            findings.append("Registry source keys must be non-empty strings")
            continue
        if not isinstance(entry, dict):
            findings.append(f"Registry entry {registry_name} must be an object")
            continue

        allowed_entry = {"source_identity", "input_file", "required", "configuration_file", "approval_evidence_file", "operational_status"}
        unsupported_entry = sorted(set(entry) - allowed_entry)
        if unsupported_entry:
            findings.append(f"Unsupported registry properties for {registry_name}: " + ", ".join(unsupported_entry))

        if "required" not in entry or not isinstance(entry.get("required"), bool):
            findings.append(f"Registry entry {registry_name} required must be a boolean")

        source_identity = entry.get("source_identity")
        if not isinstance(source_identity, str) or not source_identity.strip():
            findings.append(f"Registry entry {registry_name} has no valid source_identity")
        elif source_identity in seen:
            findings.append(f"Duplicate source identity: {source_identity}")
        else:
            seen.add(source_identity)

        if source_identity != registry_name:
            findings.append(
                f"Registry key {registry_name} does not match source_identity {source_identity}"
            )

        for name in ("input_file", "configuration_file", "approval_evidence_file"):
            value = entry.get(name)
            if not isinstance(value, str) or not value.strip():
                findings.append(f"Registry entry {registry_name} is missing {name}")

        if entry.get("operational_status") != "approved":
            findings.append(f"Registry entry {registry_name} must have operational_status approved")

        configuration_file = entry.get("configuration_file")
        if isinstance(configuration_file, str):
            config_path = base / configuration_file
            if not config_path.is_file():
                findings.append(f"Missing source configuration: {config_path}")
            else:
                try:
                    config = load_source_config(config_path)
                except (RegistryValidationError, FileNotFoundError) as exc:
                    findings.append(str(exc))
                else:
                    if config.get("source_identity") != source_identity:
                        findings.append(
                            f"Configuration source_identity mismatch for {registry_name}"
                        )

        approval_evidence_file = entry.get("approval_evidence_file")
        if isinstance(approval_evidence_file, str):
            evidence_path = base / approval_evidence_file
            if not evidence_path.is_file():
                findings.append(f"Missing approval evidence: {evidence_path}")
            elif isinstance(configuration_file, str) and isinstance(source_identity, str):
                try:
                    from .approval import verify_approved_configuration

                    verify_approved_configuration(
                        base / configuration_file,
                        evidence_path,
                        source_identity,
                    )
                except (ValueError, FileNotFoundError) as exc:
                    findings.append(str(exc))

        input_file = entry.get("input_file")
        if isinstance(input_file, str) and not (base / input_file).is_file():
            findings.append(f"Missing operational input file: {base / input_file}")

    return findings


def load_registry(path: str | Path) -> dict[str, Any]:
    registry_path = Path(path)
    registry = load_json_strict(registry_path)
    findings = validate_registry(registry, registry_path.parent.parent)
    if findings:
        raise RegistryValidationError(
            f"Invalid source registry {registry_path}: " + "; ".join(findings)
        )
    return registry
