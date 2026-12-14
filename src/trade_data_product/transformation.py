"""Configuration-driven canonical transformation helpers."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Mapping

from .financial import exact_multiply


def _missing(value: object) -> bool:
    return value is None or not str(value).strip()


def normalize_currency(value: object) -> str:
    return "" if _missing(value) else str(value).strip().upper()


def parse_decimal(value: object) -> tuple[Decimal | None, str | None]:
    if _missing(value):
        return None, "missing"
    try:
        number = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        return None, "invalid_numeric"
    if not number.is_finite():
        return None, "invalid_numeric"
    return number, None


def transform_source_record(record: Mapping[str, object], source_config: Mapping[str, object] | None = None) -> dict[str, object]:
    """Transform a source record using an explicitly verified source configuration."""
    if source_config is None:
        raise ValueError("Source configuration is required for canonical transformation")

    mappings = source_config.get("mappings")
    if not isinstance(mappings, dict):
        raise ValueError("Verified source configuration mappings must be an object")
    target_to_source = {
        mapping["target"]: source_field
        for source_field, mapping in mappings.items()
        if isinstance(mapping, dict) and isinstance(mapping.get("target"), str)
    }
    source_id = str(source_config.get("source_identity") or "")
    if not source_id:
        raise ValueError("Verified source configuration is missing source identity")

    original_values: dict[str, object] = {}
    normalized_values: dict[str, object] = {}
    transformed: dict[str, object] = {
        "source_system": source_id,
        "trade_id": "",
        "book": "",
        "instrument": "",
        "units": None,
        "price": None,
        "currency": "",
        "trade_value": None,
        "__source_file": record.get("__source_file"),
        "__source_row": record.get("__source_row"),
        "__source_ordinal": record.get("__source_ordinal"),
        "__source_physical_line": record.get("__source_physical_line"),
        "__source_physical_start_line": record.get("__source_physical_start_line"),
        "__raw_source_attributes": dict(record),
    }

    for target in ("trade_id", "book", "instrument", "currency"):
        source_field = target_to_source.get(target)
        if source_field is None:
            continue
        original = record.get(source_field)
        original_values[target] = original
        if target == "currency":
            normalized = normalize_currency(original)
        else:
            normalized = "" if _missing(original) else str(original).strip()
        normalized_values[target] = normalized
        transformed[target] = normalized

    units_source = target_to_source.get("units")
    price_source = target_to_source.get("price")
    original_units = record.get(units_source) if units_source is not None else None
    original_price = record.get(price_source) if price_source is not None else None
    original_values["units"] = original_units
    original_values["price"] = original_price

    units, units_error = parse_decimal(original_units)
    price, price_error = parse_decimal(original_price)
    normalized_values["units"] = units
    normalized_values["price"] = price
    transformed["units"] = units
    transformed["price"] = price

    if units is not None and price is not None:
        try:
            transformed["trade_value"] = exact_multiply(units, price)
        except Exception as exc:
            transformed["trade_value"] = None
            transformed["__trade_value_error"] = str(exc)

    transformed["__original_values"] = original_values
    transformed["__normalized_values"] = normalized_values
    transformed["__numeric_errors"] = {"units": units_error, "price": price_error}
    return transformed
