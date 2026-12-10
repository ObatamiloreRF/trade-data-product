"""Canonical transformation helpers."""

from __future__ import annotations

from copy import deepcopy
from decimal import Decimal, InvalidOperation
from typing import Iterable, Mapping


SOURCE_MAPPINGS = {
    "SOURCE_A": {
        "trade_id": "Trade_ID",
        "book": "Book",
        "instrument": "Instrument",
        "quantity": "Quantity",
        "price": "Price",
        "currency": "Currency",
    },
    "SOURCE_B": {
        "trade_id": "Transaction_Ref",
        "book": "Portfolio",
        "instrument": "Security",
        "quantity": "Units",
        "price": "Trade_Price",
        "currency": "CCY",
    },
}


def _missing(value: object) -> bool:
    return value is None or not str(value).strip()


def normalize_currency(value: object) -> str:
    if _missing(value):
        return ""
    return str(value).strip().upper()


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


def transform_source_record(record: Mapping[str, object]) -> dict[str, object]:
    source_system = str(record["source_system"])
    if source_system not in SOURCE_MAPPINGS:
        raise ValueError(f"Unsupported source system: {source_system}")

    mapping = SOURCE_MAPPINGS[source_system]
    transformed: dict[str, object] = {
        "source_system": source_system,
        "trade_id": str(record[mapping["trade_id"]]).strip() if not _missing(record[mapping["trade_id"]]) else "",
        "book": str(record[mapping["book"]]).strip() if not _missing(record[mapping["book"]]) else "",
        "instrument": str(record[mapping["instrument"]]).strip() if not _missing(record[mapping["instrument"]]) else "",
        "quantity": None,
        "price": None,
        "currency": normalize_currency(record[mapping["currency"]]),
        "trade_value": None,
        "__source_row": record.get("__source_row"),
    }

    original_quantity = record[mapping["quantity"]]
    original_price = record[mapping["price"]]
    quantity, quantity_error = parse_decimal(original_quantity)
    price, price_error = parse_decimal(original_price)
    transformed["quantity"] = quantity
    transformed["price"] = price

    if quantity is not None and price is not None:
        transformed["trade_value"] = quantity * price

    transformed["__numeric_errors"] = {
        "quantity": quantity_error,
        "price": price_error,
    }
    return transformed
