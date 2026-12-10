"""Canonical publication and currency-safe consumption outputs."""

from __future__ import annotations

import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Iterable, Mapping


CANONICAL_COLUMNS = (
    "trade_id",
    "source_system",
    "book",
    "instrument",
    "quantity",
    "price",
    "currency",
    "trade_value",
)


def decimal_text(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, Decimal):
        return str(value)
    return str(value)


def write_canonical_csv(records: Iterable[Mapping[str, object]], path: str | Path) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CANONICAL_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for record in records:
            row = {name: decimal_text(record.get(name)) for name in CANONICAL_COLUMNS}
            writer.writerow(row)


def aggregate_traded_value(records: Iterable[Mapping[str, object]]) -> list[dict[str, object]]:
    """Aggregate by book and currency only; never combine currencies or apply FX."""
    totals: dict[tuple[str, str], dict[str, object]] = {}

    for record in records:
        key = (str(record.get("book") or ""), str(record.get("currency") or ""))
        if key not in totals:
            totals[key] = {"book": key[0], "currency": key[1], "trade_count": 0, "traded_value": Decimal("0")}
        totals[key]["trade_count"] = int(totals[key]["trade_count"]) + 1
        value = record.get("trade_value")
        if isinstance(value, Decimal):
            totals[key]["traded_value"] = Decimal(totals[key]["traded_value"]) + value

    return [totals[key] for key in sorted(totals)]


def write_consumption_csv(records: Iterable[Mapping[str, object]], path: str | Path) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=("book", "currency", "trade_count", "traded_value"))
        writer.writeheader()
        for record in records:
            writer.writerow({
                "book": record["book"],
                "currency": record["currency"],
                "trade_count": record["trade_count"],
                "traded_value": decimal_text(record["traded_value"]),
            })
