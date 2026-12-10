import json

from trade_data_product.main import run_product


def test_baseline_end_to_end_run(tmp_path):
    result = run_product(
        "fixtures/baseline/source_a.csv",
        "fixtures/baseline/source_b.csv",
        "config/approved/mappings.json",
        str(tmp_path),
    )

    assert result["input_count"] == 4
    assert result["reconciliation"]["reconciled"] is True
    assert (tmp_path / "canonical_trades.csv").is_file()
    assert (tmp_path / "quality_findings.csv").is_file()
    assert (tmp_path / "execution_summary.json").is_file()
    assert (tmp_path / "consumption_book_currency.csv").is_file()


def test_extended_end_to_end_run_reconciles(tmp_path):
    result = run_product(
        "fixtures/extended/source_a.csv",
        "fixtures/extended/source_b.csv",
        "config/approved/mappings.json",
        str(tmp_path),
    )

    assert result["input_count"] == 37
    assert result["reconciliation"]["reconciled"] is True
