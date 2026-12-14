"""Strict JSON loading utilities for configuration and evidence files."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class DuplicateJSONKeyError(ValueError):
    """Raised when a JSON object contains duplicate keys, including nested objects."""


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJSONKeyError(f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def _reject_json_constant(value: str) -> Any:
    raise ValueError(f"Nonstandard JSON constant is not allowed: {value}")


def load_json_strict_bytes(raw: bytes) -> dict[str, Any]:
    """Parse JSON bytes strictly, rejecting duplicate keys and nonstandard constants."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Configuration bytes must be valid UTF-8") from exc

    try:
        value = json.loads(
            text,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_json_constant,
        )
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON syntax: line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc

    if not isinstance(value, dict):
        raise ValueError("JSON root must be an object")
    return value


def load_json_strict(path: str | Path) -> dict[str, Any]:
    """Read a JSON file once and apply the same strict byte parser."""
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(f"JSON file not found: {source}")
    try:
        raw = source.read_bytes()
        return load_json_strict_bytes(raw)
    except DuplicateJSONKeyError:
        raise
    except ValueError as exc:
        raise ValueError(f"Invalid JSON in {source}: {exc}") from exc
