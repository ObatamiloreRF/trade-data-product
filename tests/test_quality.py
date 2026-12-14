from trade_data_product.quality import evaluate_duplicates, evaluate_record
from trade_data_product.registry import load_source_config
from trade_data_product.transformation import transform_source_record


def source_record(trade_id="T001", source="SOURCE_A", instrument="AAPL", quantity="100", price="185.50", currency="USD", row="2"):
    if source == "SOURCE_A":
        source_config = load_source_config("config/approved/source_a.json")
        raw = {"source_system": source, "Trade_ID": trade_id, "Book": "EQ_US", "Instrument": instrument,
               "Quantity": quantity, "Price": price, "Currency": currency, "__source_row": row,
               "__source_ordinal": 1, "__source_physical_line": 2}
    else:
        source_config = load_source_config("config/approved/source_b.json")
        raw = {"source_system": source, "Transaction_Ref": trade_id, "Portfolio": "EQ_US", "Security": instrument,
               "Units": quantity, "Trade_Price": price, "CCY": currency, "__source_row": row,
               "__source_ordinal": 1, "__source_physical_line": 2}
    return transform_source_record(raw, source_config)


def test_missing_identifier_is_quarantined():
    record = source_record(trade_id="", source="SOURCE_A")
    findings, disposition = evaluate_record(record)

    assert disposition == "Quarantined"
    assert any(finding["field_name"] == "trade_id" for finding in findings)


def test_missing_units_is_quarantined():
    record = source_record(quantity="   ")
    findings, disposition = evaluate_record(record)

    assert disposition == "Quarantined"
    assert any(finding["field_name"] == "units" for finding in findings)


def test_exact_duplicate_is_detected():
    records = [source_record(row="2"), source_record(row="3")]
    decisions = evaluate_duplicates(records)

    assert decisions[("SOURCE_A", "T001")]["disposition"] == "exact_duplicate"


def test_conflicting_duplicate_is_detected():
    records = [source_record(row="2"), source_record(trade_id="T001", instrument="MSFT", row="3")]
    decisions = evaluate_duplicates(records)

    assert decisions[("SOURCE_A", "T001")]["disposition"] == "conflicting_duplicate"


def test_cross_source_collision_is_separate():
    source_a = source_record(trade_id="T001", source="SOURCE_A")
    source_b = source_record(trade_id="T001", source="SOURCE_B")
    decisions = evaluate_duplicates([source_a, source_b])

    assert ("SOURCE_A", "T001") in decisions
    assert ("SOURCE_B", "T001") in decisions
