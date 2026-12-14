"""Source configuration loading and canonical mapping helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from .json_utils import load_json_strict
from .registry import load_source_config


CANONICAL_FIELDS = (
    "trade_id", "source_system", "book", "instrument", "units",
    "price", "currency", "trade_value",
)

MAPPED_CANONICAL_FIELDS = ("trade_id", "book", "instrument", "units", "price", "currency")

LEGACY_SOURCE_FIELDS = {
    "SOURCE_A": ("Trade_ID", "Book", "Instrument", "Quantity", "Price", "Currency"),
    "SOURCE_B": ("Transaction_Ref", "Portfolio", "Security", "Units", "Trade_Price", "CCY"),
}


def load_schema(path: str | Path) -> dict[str, Any]:
    from .json_utils import load_json_strict_bytes

    source = Path(path)
    data = load_json_strict_bytes(source.read_bytes())
    fields = data.get("fields")
    if not isinstance(fields, dict):
        raise ValueError("Canonical schema must contain a fields object")
    missing = [name for name in CANONICAL_FIELDS if name not in fields]
    if missing:
        raise ValueError(f"Canonical schema is missing fields: {', '.join(missing)}")
    return data


def validate_mapping_config(config: Mapping[str, Any]) -> list[str]:
    """Validate a legacy mapping artifact for compatibility tests and migration."""
    findings: list[str] = []
    if config.get("status") != "approved":
        findings.append("Mapping configuration is not approved")

    mappings = config.get("mappings")
    if not isinstance(mappings, dict):
        return findings + ["Mapping configuration must contain a mappings object"]

    for source_system, source_fields in LEGACY_SOURCE_FIELDS.items():
        source_mapping = mappings.get(source_system)
        if not isinstance(source_mapping, dict):
            findings.append(f"Missing mapping object for {source_system}")
            continue
        for source_field in source_fields:
            if source_field not in source_mapping:
                findings.append(f"Missing source mapping: {source_system}.{source_field}")
        targets = list(source_mapping.values())
        duplicates = sorted({name for name in targets if targets.count(name) > 1})
        if duplicates:
            findings.append("Duplicate canonical targets: " + ", ".join(duplicates))
        unknown = sorted(set(targets) - set(CANONICAL_FIELDS))
        if unknown:
            findings.append("Unknown canonical targets: " + ", ".join(unknown))

    return findings


def load_approved_mapping(path: str | Path) -> dict[str, Any]:
    config = load_json_strict(path)
    findings = validate_mapping_config(config)
    if findings:
        raise ValueError("Invalid mapping configuration: " + "; ".join(findings))
    return config


def get_source_mapping(source_config: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """Return validated source-field mapping objects from a source configuration."""
    mappings = source_config.get("mappings")
    if not isinstance(mappings, dict):
        raise ValueError("Source configuration mappings must be an object")
    return mappings


def load_source_configuration(path: str | Path) -> dict[str, Any]:
    """Load and validate a separate approved source configuration."""
    return load_source_config(path)
