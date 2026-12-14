"""Reusable strict CSV structure, profiling and compatibility utilities."""

from __future__ import annotations

import csv
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


class SourceStructureError(ValueError):
    """Raised when a source CSV has an ambiguous or unusable structure."""


def _read_structured_csv(path: str | Path) -> tuple[list[str], list[dict[str, object]]]:
    source_path = Path(path)
    if not source_path.is_file():
        raise FileNotFoundError(f"Source input file not found: {source_path}")

    try:
        with source_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.reader(handle, strict=True)
            try:
                header = next(reader)
            except StopIteration:
                raise SourceStructureError(f"Source CSV is empty: {source_path}")

            normalized_header = [name.strip() for name in header]
            if not normalized_header or any(not name for name in normalized_header):
                raise SourceStructureError("CSV contains an empty or ambiguous header name")

            duplicates = sorted(name for name, count in Counter(normalized_header).items() if count > 1)
            if duplicates:
                raise SourceStructureError("Duplicate CSV headers are not permitted: " + ", ".join(duplicates))

            rows: list[dict[str, object]] = []
            logical_ordinal = 0
            while True:
                start_line = reader.line_num + 1
                try:
                    raw_row = next(reader)
                except StopIteration:
                    break
                logical_ordinal += 1
                end_line = reader.line_num
                if len(raw_row) != len(normalized_header):
                    raise SourceStructureError(
                        f"Malformed CSV record widths at logical record {logical_ordinal}, physical lines {start_line}-{end_line}"
                    )
                rows.append({
                    "raw": dict(zip(normalized_header, raw_row)),
                    "logical_ordinal": logical_ordinal,
                    "physical_start_line": start_line,
                    "physical_end_line": end_line,
                })
    except csv.Error as exc:
        raise SourceStructureError(f"Malformed CSV syntax in {source_path}: {exc}") from exc

    return normalized_header, rows


def profile_source_csv(path: str | Path, required_columns: list[str] | tuple[str, ...]) -> dict[str, Any]:
    source_path = Path(path)
    header, structured_rows = _read_structured_csv(source_path)

    missing = [name for name in required_columns if name not in header]
    column_values = {name: [] for name in header}
    missing_counts = {name: 0 for name in header}
    whitespace_counts = {name: 0 for name in header}

    for structured in structured_rows:
        raw_row = structured["raw"]
        for name in header:
            value = raw_row[name]
            column_values[name].append(value)
            if value.strip() == "":
                missing_counts[name] += 1
            if value != value.strip():
                whitespace_counts[name] += 1

    return {
        "source_file": str(source_path),
        "record_count": len(structured_rows),
        "header": header,
        "column_count": len(header),
        "missing_required_columns": missing,
        "additional_columns": [name for name in header if name not in required_columns],
        "missing_counts": missing_counts,
        "whitespace_counts": whitespace_counts,
        "raw_distinct_values": {name: dict(Counter(values)) for name, values in column_values.items()},
        "record_positions": [
            {
                "logical_ordinal": row["logical_ordinal"],
                "physical_start_line": row["physical_start_line"],
                "physical_end_line": row["physical_end_line"],
            }
            for row in structured_rows
        ],
        "reordered_columns": header != list(required_columns),
    }


def read_source_csv_rows(path: str | Path, required_columns: list[str] | tuple[str, ...]) -> list[dict[str, object]]:
    profile = profile_source_csv(path, required_columns)
    if profile["missing_required_columns"]:
        raise SourceStructureError("missing required columns: " + ", ".join(profile["missing_required_columns"]))

    source_path = Path(path)
    _, structured_rows = _read_structured_csv(source_path)
    rows: list[dict[str, object]] = []
    for structured in structured_rows:
        record = dict(structured["raw"])
        record["__source_file"] = str(source_path)
        record["__source_ordinal"] = structured["logical_ordinal"]
        record["__source_row"] = structured["physical_end_line"]
        record["__source_physical_start_line"] = structured["physical_start_line"]
        record["__source_physical_line"] = structured["physical_end_line"]
        rows.append(record)
    return rows


def profile_numeric_column(values: list[str]) -> dict[str, object]:
    finite: list[Decimal] = []
    invalid: list[str] = []
    nonfinite: list[str] = []

    for value in values:
        text = value.strip()
        if not text:
            continue
        try:
            number = Decimal(text)
        except (InvalidOperation, ValueError):
            invalid.append(value)
            continue
        if not number.is_finite():
            nonfinite.append(value)
        else:
            finite.append(number)

    return {
        "finite_count": len(finite),
        "invalid_values": invalid,
        "nonfinite_values": nonfinite,
        "minimum": min(finite) if finite else None,
        "maximum": max(finite) if finite else None,
        "fractional_count": sum(number != number.to_integral_value() for number in finite),
        "zero_count": sum(number == 0 for number in finite),
        "negative_count": sum(number < 0 for number in finite),
    }
