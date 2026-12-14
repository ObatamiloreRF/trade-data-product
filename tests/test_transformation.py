from decimal import Decimal

import pytest

from trade_data_product.registry import load_source_config
from trade_data_product.transformation import normalize_currency, parse_decimal, transform_source_record


def test_currency_trim_and_uppercase():
    assert normalize_currency("  usd ") == "USD"
    assert normalize_currency("eur") == "EUR"


def test_decimal_parser_accepts_exact_values():
    value, error = parse_decimal("185.50")
    assert value == Decimal("185.50")
    assert error is None


def test_decimal_parser_rejects_invalid_value():
    value, error = parse_decimal("not-a-number")
    assert value is None
    assert error == "invalid_numeric"


def test_missing_decimal_is_distinguished():
    value, error = parse_decimal("   ")
    assert value is None
    assert error == "missing"


def test_source_a_transform_calculates_proposed_trade_value():
    record = {
        "source_system": "SOURCE_A",
        "Trade_ID": " T001 ",
        "Book": "EQ_US",
        "Instrument": "AAPL",
        "Quantity": "100",
        "Price": "185.50",
        "Currency": " usd ",
        "__source_row": "2",
    }

    source_config = load_source_config("config/approved/source_a.json")
    transformed = transform_source_record(record, source_config)

    assert transformed["trade_id"] == "T001"
    assert transformed["units"] == Decimal("100")
    assert transformed["price"] == Decimal("185.50")
    assert transformed["currency"] == "USD"
    assert transformed["trade_value"] == Decimal("18550.00")


def test_source_a_transform_calculates_approved_trade_value():
    source_config = load_source_config("config/approved/source_a.json")
    record = {
        "source_system": "SOURCE_A",
        "Trade_ID": " T001 ",
        "Book": "EQ_US",
        "Instrument": "AAPL",
        "Quantity": "100",
        "Price": "185.50",
        "Currency": " usd ",
        "__source_row": "2",
    }

    transformed = transform_source_record(record, source_config)

    assert transformed["trade_id"] == "T001"
    assert transformed["units"] == Decimal("100")
    assert transformed["price"] == Decimal("185.50")
    assert transformed["currency"] == "USD"
    assert transformed["trade_value"] == Decimal("18550.00")
