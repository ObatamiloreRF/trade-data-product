import csv

import pytest

from trade_data_product.adapters import read_source_csv

SOURCE_A_COLUMNS = ("Trade_ID", "Book", "Instrument", "Quantity", "Price", "Currency")
SOURCE_B_COLUMNS = ("Transaction_Ref", "Portfolio", "Security", "Units", "Trade_Price", "CCY")


def test_source_a_adapter_assigns_provenance(tmp_path):
    source = tmp_path / "source_a.csv"
    source.write_text(
        "Trade_ID,Book,Instrument,Quantity,Price,Currency\n"
        "T001,EQ_US,AAPL,100,185.50,USD\n",
        encoding="utf-8",
    )

    records = list(read_source_csv(source, "SOURCE_A", SOURCE_A_COLUMNS))

    assert records[0]["Trade_ID"] == "T001"
    assert records[0]["source_system"] == "SOURCE_A"
    assert records[0]["__source_row"] == 2
    assert records[0]["__source_ordinal"] == 1
    assert records[0]["__source_physical_line"] == 2


def test_source_b_adapter_rejects_missing_required_column(tmp_path):
    source = tmp_path / "source_b.csv"
    source.write_text("Transaction_Ref,Portfolio,Security,Units,Trade_Price\nB1,EQ,ABC,1,2\n", encoding="utf-8")

    with pytest.raises(ValueError, match="missing required columns: CCY"):
        list(read_source_csv(source, "SOURCE_B", SOURCE_B_COLUMNS))


def test_baseline_source_a_fixture_has_original_records():
    with open("fixtures/baseline/source_a.csv", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    assert [row["Trade_ID"] for row in rows] == ["T001", "T002"]
