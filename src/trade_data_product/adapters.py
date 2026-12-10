"""CSV source adapters for the two supported trade sources."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterator, Mapping


REQUIRED_SOURCE_COLUMNS = {
    "SOURCE_A": ("Trade_ID", "Book", "Instrument", "Quantity", "Price", "Currency"),
    "SOURCE_B": ("Transaction_Ref", "Portfolio", "Security", "Units", "Trade_Price", "CCY"),
}


def read_source_csv(path: str | Path, source_system: str) -> Iterator[dict[str, str]]:
    """Read a source CSV and add source-system provenance."""
    if source_system not in REQUIRED_SOURCE_COLUMNS:
        raise ValueError(f"Unsupported source system: {source_system}")

    source_path = Path(path)
    if not source_path.is_file():
        raise FileNotFoundError(f"Source input file not found: {source_path}")

    with source_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = tuple(reader.fieldnames or ())
        missing = [name for name in REQUIRED_SOURCE_COLUMNS[source_system] if name not in fieldnames]
        if missing:
            raise ValueError(
                f"Source {source_system} is missing required columns: {', '.join(missing)}"
            )

        for row_number, row in enumerate(reader, start=2):
            record: dict[str, str] = dict(row)
            record["source_system"] = source_system
            record["__source_row"] = str(row_number)
            yield record
