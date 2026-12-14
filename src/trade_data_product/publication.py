"""Canonical publication and currency-safe consumption outputs."""

from __future__ import annotations

import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Iterable, Mapping

from .financial import exact_abs, exact_sum


CANONICAL_COLUMNS = (
    "trade_id",
    "source_system",
    "book",
    "instrument",
    "units",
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
            writer.writerow({name: decimal_text(record.get(name)) for name in CANONICAL_COLUMNS})


def aggregate_traded_value(records: Iterable[Mapping[str, object]]) -> list[dict[str, object]]:
    """Aggregate signed and gross trade values by book and currency with exact Decimal utilities."""
    groups: dict[tuple[str, str], list[Decimal]] = {}

    for record in records:
        key = (str(record.get("book") or ""), str(record.get("currency") or ""))
        value = record.get("trade_value")
        if isinstance(value, Decimal):
            groups.setdefault(key, []).append(value)

    totals: list[dict[str, object]] = []
    for key in sorted(groups):
        values = groups[key]
        totals.append({
            "book": key[0],
            "currency": key[1],
            "trade_count": len(values),
            "signed_traded_value": exact_sum(values),
            "gross_traded_value": exact_sum([exact_abs(value) for value in values]),
        })

    return totals


def write_consumption_csv(records: Iterable[Mapping[str, object]], path: str | Path) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = (
        "book",
        "currency",
        "trade_count",
        "signed_traded_value",
        "gross_traded_value",
    )
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for record in records:
            writer.writerow({
                "book": record["book"],
                "currency": record["currency"],
                "trade_count": record["trade_count"],
                "signed_traded_value": decimal_text(record["signed_traded_value"]),
                "gross_traded_value": decimal_text(record["gross_traded_value"]),
            })
