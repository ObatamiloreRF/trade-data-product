from trade_data_product.pipeline import process_sources


def test_baseline_sources_process_reproducibly():
    result = process_sources(
        "fixtures/baseline/source_a.csv",
        "fixtures/baseline/source_b.csv",
        "config/approved/mappings.json",
    )

    assert result["input_count"] == 4
    assert len(result["published"] + result["quarantined"] + result["excluded"]) == 4


def test_extended_sources_reconcile_all_input_records():
    result = process_sources(
        "fixtures/extended/source_a.csv",
        "fixtures/extended/source_b.csv",
        "config/approved/mappings.json",
    )

    total = len(result["published"] + result["quarantined"] + result["excluded"])
    assert total == result["input_count"]
