"""Mapping configuration loading and structural validation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .json_utils import load_json_strict


CANONICAL_FIELDS = (
    "trade_id",
    "source_system",
    "book",
    "instrument",
    "units",
    "price",
    "currency",
    "trade_value",
)

SOURCE_FIELDS = {
    "SOURCE_A": ("Trade_ID", "Book", "Instrument", "Quantity", "Price", "Currency"),
    "SOURCE_B": ("Transaction_Ref", "Portfolio", "Security", "Units", "Trade_Price", "CCY"),
}


def load_schema(path: str | Path) -> dict[str, Any]:
    with Path(path).open("rb") as handle:
        raw = handle.read()
    from .json_utils import load_json_strict_bytes

    data = load_json_strict_bytes(raw)
    fields = data.get("fields")
    if not isinstance(fields, dict):
        raise ValueError("Canonical schema must contain a fields object")

    missing = [name for name in CANONICAL_FIELDS if name not in fields]
    if missing:
        raise ValueError(f"Canonical schema is missing fields: {', '.join(missing)}")
    return data


def validate_mapping_config(config: dict[str, Any]) -> list[str]:
    """Validate approved mapping structure and return all findings."""
    findings: list[str] = []

    if config.get("status") != "approved":
        findings.append("Mapping configuration is not approved")

    mappings = config.get("mappings")
    if not isinstance(mappings, dict):
        return findings + ["Mapping configuration must contain a mappings object"]

    for source_system, source_fields in SOURCE_FIELDS.items():
        source_mapping = mappings.get(source_system)
        if not isinstance(source_mapping, dict):
            findings.append(f"Missing mapping object for {source_system}")
            continue

        for source_field in source_fields:
            if source_field not in source_mapping:
                findings.append(f"Missing source mapping: {source_system}.{source_field}")

        targets = list(source_mapping.values())
        duplicate_targets = sorted({name for name in targets if targets.count(name) > 1})
        if duplicate_targets:
            findings.append(
                f"Duplicate canonical targets for {source_system}: {', '.join(duplicate_targets)}"
            )

        unknown_targets = sorted(set(targets) - set(CANONICAL_FIELDS))
        if unknown_targets:
            findings.append(
                f"Unknown canonical targets for {source_system}: {', '.join(unknown_targets)}"
            )

    return findings


def load_approved_mapping(path: str | Path) -> dict[str, Any]:
    config = load_json_strict(path)
    findings = validate_mapping_config(config)
    if findings:
        raise ValueError("Invalid mapping configuration: " + "; ".join(findings))
    return config
