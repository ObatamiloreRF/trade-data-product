from decimal import Decimal

from trade_data_product.publication import aggregate_traded_value, write_canonical_csv, write_consumption_csv
from trade_data_product.reconciliation import reconcile_records


def test_reconciliation_accounts_for_every_input():
    published = [{"trade_id": "T1"}]
    quarantined = [{"trade_id": "T2"}]
    excluded = [{"trade_id": "T1"}]

    summary = reconcile_records(3, published, quarantined, excluded)

    assert summary["reconciled"] is True
    assert summary["published_count"] == 1
    assert summary["quarantined_count"] == 1
    assert summary["excluded_count"] == 1


def test_reconciliation_detects_unaccounted_record():
    summary = reconcile_records(4, [{"trade_id": "T1"}], [], [])
    assert summary["reconciled"] is False
    assert summary["unaccounted_count"] == 3


def test_consumption_groups_by_book_and_currency():
    records = [
        {"book": "EQ_US", "currency": "USD", "trade_value": Decimal("18550.00")},
        {"book": "EQ_US", "currency": "USD", "trade_value": Decimal("84000.00")},
        {"book": "EQ_US", "currency": "GBP", "trade_value": Decimal("375.00")},
    ]

    result = aggregate_traded_value(records)

    usd = next(row for row in result if row["currency"] == "USD")
    gbp = next(row for row in result if row["currency"] == "GBP")
    assert usd["trade_count"] == 2
    assert usd["traded_value"] == Decimal("102550.00")
    assert gbp["trade_count"] == 1


def test_canonical_csv_writes_approved_columns(tmp_path):
    path = tmp_path / "canonical.csv"
    write_canonical_csv([{
        "trade_id": "T001", "source_system": "SOURCE_A", "book": "EQ_US",
        "instrument": "AAPL", "quantity": Decimal("100"), "price": Decimal("185.50"),
        "currency": "USD", "trade_value": Decimal("18550.00"),
    }], path)

    content = path.read_text()
    assert "trade_id,source_system,book,instrument,quantity,price,currency,trade_value" in content
