"""Reusable generic CSV source adapters."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

from .profiling import read_source_csv_rows


def read_source_csv(
    path: str | Path,
    source_system: str,
    required_columns: list[str] | tuple[str, ...],
) -> Iterator[dict[str, object]]:
    """Read structurally valid CSV rows; required columns come from verified source configuration."""
    for row in read_source_csv_rows(Path(path), tuple(required_columns)):
        row["source_system"] = source_system
        yield row
