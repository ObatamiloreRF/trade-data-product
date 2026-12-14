import csv
from decimal import Decimal

import pytest

from trade_data_product.adapters import read_source_csv
from trade_data_product.financial import exact_multiply
from trade_data_product.pipeline import process_sources
from trade_data_product.publication import aggregate_traded_value
from trade_data_product.profiling import SourceStructureError, profile_source_csv
from trade_data_product.registry import load_source_config
from trade_data_product.transformation import transform_source_record


def test_exact_decimal_multiply_and_distinct_high_precision():
    assert exact_multiply(Decimal("12345678901234567890.12345"), Decimal("9.8765")) == Decimal("121932097668043209766.804253925")
    assert Decimal("9007199254740992.000000000000000001") != Decimal("9007199254740992.000000000000000002")


def test_different_source_columns_use_configuration_mapping(tmp_path):
    source = tmp_path / "generic.csv"
    source.write_text(
        "Execution_ID,Trading_Desk,Ticker,Executed_Units,Unit_Price,Settlement_Currency\n"
        "X1,EQ_US,AAPL,100,185.50,USD\n",
        encoding="utf-8",
    )

    generic_config = {
        "source_identity": "GENERIC_TEST_SOURCE",
        "configuration_id": "TEST_GENERIC_1",
        "configuration_version": "1",
        "structure": {"required_columns": ["Execution_ID", "Trading_Desk", "Ticker", "Executed_Units", "Unit_Price", "Settlement_Currency"]},
        "mappings": {
            "Execution_ID": {"target": "trade_id", "transformations": ["trim_outer_whitespace"]},
            "Trading_Desk": {"target": "book", "transformations": ["trim_outer_whitespace"]},
            "Ticker": {"target": "instrument", "transformations": ["trim_outer_whitespace"]},
            "Executed_Units": {"target": "units", "transformations": ["parse_exact_decimal"]},
            "Unit_Price": {"target": "price", "transformations": ["parse_exact_decimal"]},
            "Settlement_Currency": {"target": "currency", "transformations": ["trim_outer_whitespace", "uppercase_currency", "validate_supported_currency"]},
        },
        "supported_validation_rules": {"supported_currencies": ["USD", "CAD", "GBP", "EUR"]},
        "derived_fields": {"source_system": "GENERIC_TEST_SOURCE", "trade_value": "units * price"},
    }

    with source.open("r", encoding="utf-8", newline="") as handle:
        raw = next(csv.DictReader(handle))
    raw["source_system"] = "GENERIC_TEST_SOURCE"
    raw["__source_row"] = 2
    raw["__source_ordinal"] = 1
    raw["__source_physical_line"] = 2

    transformed = transform_source_record(raw, generic_config)

    assert transformed["trade_id"] == "X1"
    assert transformed["source_system"] == "GENERIC_TEST_SOURCE"
    assert transformed["units"] == Decimal("100")
    assert transformed["trade_value"] == Decimal("18550.00")


def test_adapter_preserves_physical_and_ordinal_lineage(tmp_path):
    source = tmp_path / "source.csv"
    source.write_text("Trade_ID,Book,Instrument,Quantity,Price,Currency\nT1,EQ_US,AAPL,1,10.00,USD\n", encoding="utf-8")
    rows = list(read_source_csv(source, "SOURCE_A", source_a_config()["structure"]["required_columns"]))

    assert rows[0]["__source_ordinal"] == 1
    assert rows[0]["__source_row"] == 2
    assert rows[0]["__source_physical_line"] == 2


def test_structural_csv_failures_are_controlled(tmp_path):
    duplicate = tmp_path / "duplicate.csv"
    duplicate.write_text("Trade_ID,Trade_ID,Book\nT1,T1,EQ_US\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate CSV headers"):
        profile_source_csv(duplicate, ("Trade_ID", "Book"))

    malformed = tmp_path / "malformed.csv"
    malformed.write_text("Trade_ID,Book,Instrument,Quantity,Price,Currency\nT1,EQ_US,AAPL,1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Malformed CSV record widths"):
        profile_source_csv(malformed, ("Trade_ID", "Book", "Instrument", "Quantity", "Price", "Currency"))


def test_missing_malformed_and_nonfinite_numbers_are_quarantined():
    from trade_data_product.quality import evaluate_record
    from trade_data_product.transformation import transform_source_record

    for units, price in (("", "10.00"), ("abc", "10.00"), ("NaN", "10.00"), ("1", "Infinity")):
        raw = {
            "source_system": "SOURCE_A", "Trade_ID": "T1", "Book": "EQ_US",
            "Instrument": "AAPL", "Quantity": units, "Price": price,
            "Currency": "USD", "__source_row": "2", "__source_ordinal": 1,
            "__source_physical_line": 2,
        }
        candidate = transform_source_record(raw, source_a_config())
        _, disposition = evaluate_record(candidate)
        assert disposition == "Quarantined"


def test_signed_fractional_zero_units_and_nonpositive_prices():
    from trade_data_product.quality import evaluate_record
    from trade_data_product.transformation import transform_source_record

    def candidate(units, price):
        return transform_source_record({
            "source_system": "SOURCE_A", "Trade_ID": "T1", "Book": "EQ_US",
            "Instrument": "AAPL", "Quantity": units, "Price": price,
            "Currency": "USD", "__source_row": "2", "__source_ordinal": 1,
            "__source_physical_line": 2,
        }, source_a_config())

    _, disposition = evaluate_record(candidate("-12.5", "10.25"))
    assert disposition == "Published"
    _, disposition = evaluate_record(candidate("0", "10.25"))
    assert disposition == "Quarantined"
    _, disposition = evaluate_record(candidate("12.5", "0"))
    assert disposition == "Quarantined"
    _, disposition = evaluate_record(candidate("12.5", "-1"))
    assert disposition == "Quarantined"


def test_conflict_with_invalid_member_quarantines_entire_group():
    from trade_data_product.quality import evaluate_duplicates
    from trade_data_product.transformation import transform_source_record

    config = source_a_config()
    records = [
        transform_source_record({"source_system": "SOURCE_A", "Trade_ID": "T1", "Book": "EQ_US", "Instrument": "AAPL", "Quantity": "100", "Price": "10.00", "Currency": "USD", "__source_ordinal": 1}, config),
        transform_source_record({"source_system": "SOURCE_A", "Trade_ID": "T1", "Book": "EQ_US", "Instrument": "AAPL", "Quantity": "abc", "Price": "10.00", "Currency": "USD", "__source_ordinal": 2}, config),
    ]
    decisions = evaluate_duplicates(records)
    assert decisions[("SOURCE_A", "T1")]["disposition"] == "conflicting_duplicate"


def test_normalized_duplicate_equivalence_excludes_one_valid_representative():
    from trade_data_product.quality import evaluate_duplicates
    from trade_data_product.transformation import transform_source_record

    config = source_a_config()
    records = [
        transform_source_record({"source_system": "SOURCE_A", "Trade_ID": "T1", "Book": "EQ_US", "Instrument": "AAPL", "Quantity": "100", "Price": "10.00", "Currency": " usd " , "__source_ordinal": 1}, config),
        transform_source_record({"source_system": "SOURCE_A", "Trade_ID": " T1 ", "Book": "EQ_US", "Instrument": "AAPL", "Quantity": "100.0", "Price": "10.00", "Currency": "USD", "__source_ordinal": 2}, config),
    ]
    decisions = evaluate_duplicates(records)
    assert decisions[("SOURCE_A", "T1")]["disposition"] == "exact_duplicate"


def test_original_reference_baseline_dispositions_and_consumption():
    result = process_sources("reference/source_data/source_a.csv", "reference/source_data/source_b.csv")

    assert result["input_count"] == 40
    assert len(result["published"]) == 32
    assert len(result["quarantined"]) == 7
    assert len(result["excluded"]) == 1

    assert [r["trade_id"] for r in result["quarantined"] if r["source_system"] == "SOURCE_A"] == ["T011", "T014"]
    assert sorted(r["trade_id"] or "" for r in result["quarantined"] if r["source_system"] == "SOURCE_B") == ["", "TX110", "TX112", "TX113", "TX113"]
    assert [r["trade_id"] for r in result["excluded"]] == ["T003"]

    consumption = aggregate_traded_value(result["published"])
    groups = {(r["book"], r["currency"]): r for r in consumption}
    assert groups[("EQ_CA", "CAD")]["trade_count"] == 6
    assert groups[("EQ_US", "USD")]["trade_count"] == 16


def source_a_config():
    return load_source_config("config/approved/source_a.json")


# ---------------------------------------------------------------------------
# F07 additional coverage: configuration-driven engine, structure, finance, identities
# ---------------------------------------------------------------------------

GENERIC_COLUMNS = ["Settlement_Currency", "Ticker", "Extra_Note", "Execution_ID", "Unit_Price", "Executed_Units", "Trading_Desk"]


def generic_config(identity="GENERIC_TEST_SOURCE", units_column="Executed_Units", price_column="Unit_Price"):
    return {
        "source_identity": identity,
        "configuration_id": f"{identity}_CFG_1",
        "configuration_version": "1",
        "structure": {"required_columns": ["Execution_ID", "Trading_Desk", "Ticker", "Executed_Units", "Unit_Price", "Settlement_Currency"]},
        "mappings": {
            "Execution_ID": {"target": "trade_id", "transformations": ["trim_outer_whitespace"]},
            "Trading_Desk": {"target": "book", "transformations": ["trim_outer_whitespace"]},
            "Ticker": {"target": "instrument", "transformations": ["trim_outer_whitespace"]},
            units_column: {"target": "units", "transformations": ["parse_exact_decimal"]},
            price_column: {"target": "price", "transformations": ["parse_exact_decimal"]},
            "Settlement_Currency": {"target": "currency", "transformations": ["trim_outer_whitespace", "uppercase_currency", "validate_supported_currency"]},
        },
        "supported_validation_rules": {"supported_currencies": ["USD", "CAD", "GBP", "EUR"]},
        "derived_fields": {"source_system": identity, "trade_value": "units * price"},
    }


def build_registry(tmp_path, sources):
    """Create a test-only registry, configurations, approval evidence and inputs under tmp_path."""
    import hashlib
    import json

    for directory in ("config/approved", "evidence/approvals", "data"):
        (tmp_path / directory).mkdir(parents=True, exist_ok=True)

    registry = {"registry_version": "1", "sources": {}}
    evidence = {
        "approval_status": "approved",
        "approval_context": "Test-created approval evidence",
        "configurations": {},
        "proposal_reference": None,
        "human_decision": {"status": "approved", "reviewed_by": "Test fixture", "scope": "test", "corrections": None, "rejection": None},
        "deterministic_validation": {"status": "passed", "trial_evidence": "test", "configuration_bytes_verified": True},
    }
    for identity, csv_text, config in sources:
        config_path = tmp_path / f"config/approved/{identity}.json"
        config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")
        evidence["configurations"][identity] = {
            "configuration_id": config["configuration_id"],
            "configuration_fingerprint": hashlib.sha256(config_path.read_bytes()).hexdigest(),
        }
        (tmp_path / f"data/{identity}.csv").write_text(csv_text, encoding="utf-8", newline="")
        registry["sources"][identity] = {
            "source_identity": identity,
            "input_file": f"data/{identity}.csv",
            "required": True,
            "configuration_file": f"config/approved/{identity}.json",
            "approval_evidence_file": "evidence/approvals/test_evidence.json",
            "operational_status": "approved",
        }
    (tmp_path / "evidence/approvals/test_evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    registry_path = tmp_path / "config/registry.json"
    registry_path.write_text(json.dumps(registry, indent=2), encoding="utf-8")
    return registry_path


GENERIC_CSV = (
    "Settlement_Currency,Ticker,Extra_Note,Execution_ID,Unit_Price,Executed_Units,Trading_Desk\n"
    "usd,AAPL,ok,X1,10.50,-2.5,EQ_US\n"                     # ordinal 1, line 2: signed fractional, published
    "eur,SAP,\"multi\nline\",X2,2,3,EQ_EU\n"                 # ordinal 2, lines 3-4
    "gbp,BP,n,X3,0,5,EQ_UK\n"                               # ordinal 3, line 5: zero price, quarantined
    "usd,AAPL,n,X4,1.0,100,EQ_US\n"                         # ordinal 4: representative
    " usd ,AAPL,n, X4 ,1.00,100.0,EQ_US\n"                  # ordinal 5: normalized equivalent -> excluded
    "usd,AAPL,n,X5,1,100,EQ_US\n"                           # ordinal 6: valid member of conflict
    "usd,AAPL,n,X5,1,abc,EQ_US\n"                           # ordinal 7: invalid member of conflict
)


def test_registry_driven_generic_source_end_to_end(tmp_path):
    from trade_data_product.pipeline import process_registry_sources

    registry_path = build_registry(tmp_path, [("GENERIC_TEST_SOURCE", GENERIC_CSV, generic_config())])
    result = process_registry_sources(registry_path)

    by_ordinal = {r["__source_ordinal"]: r for r in result["published"] + result["quarantined"] + result["excluded"]}
    assert len(by_ordinal) == result["input_count"] == 7
    assert len(result["published"]) + len(result["quarantined"]) + len(result["excluded"]) == 7

    # reordered columns and an additional column are accepted; source column names are unchanged in raw attributes
    assert by_ordinal[1]["__raw_source_attributes"]["Extra_Note"] == "ok"
    assert by_ordinal[1]["__final_disposition"] == "Published"
    assert by_ordinal[1]["units"] == Decimal("-2.5")
    assert by_ordinal[1]["trade_value"] == Decimal("-26.250")

    # multiline quoted record: ordinal differs from physical lines
    assert (by_ordinal[2]["__source_ordinal"], by_ordinal[2]["__source_physical_start_line"], by_ordinal[2]["__source_physical_line"]) == (2, 3, 4)
    assert by_ordinal[3]["__source_physical_start_line"] == 5
    assert by_ordinal[3]["__final_disposition"] == "Quarantined"

    # normalized equivalent duplicates: one published, one excluded
    assert by_ordinal[4]["__final_disposition"] == "Published"
    assert by_ordinal[5]["__final_disposition"] == "Excluded"

    # conflict with an invalid member quarantines every member
    assert by_ordinal[6]["__final_disposition"] == "Quarantined"
    assert by_ordinal[7]["__final_disposition"] == "Quarantined"

    # raw-to-canonical association
    for record in result["published"]:
        assert record["source_system"] == "GENERIC_TEST_SOURCE"
        assert record["__raw_source_attributes"]["Execution_ID"].strip() == record["trade_id"]
        assert record["__original_values"]["trade_id"] == record["__raw_source_attributes"]["Execution_ID"]

    # finding / disposition consistency
    for finding in result["findings"]:
        owner = by_ordinal[finding["source_ordinal"]]
        assert finding["final_disposition"] == owner["__final_disposition"]
        assert finding["source_system"] == "GENERIC_TEST_SOURCE"
    assert {f["source_ordinal"] for f in result["findings"] if f["rule_id"] == "DQ-CONFLICT"} == {6, 7}
    assert {f["source_ordinal"] for f in result["findings"] if f["rule_id"] == "DQ-DUPLICATE"} == {5}


def test_same_trade_id_in_different_sources_remains_independent(tmp_path):
    from trade_data_product.pipeline import process_registry_sources

    csv_one = "Settlement_Currency,Ticker,Extra_Note,Execution_ID,Unit_Price,Executed_Units,Trading_Desk\nUSD,AAPL,n,SHARED,10,1,EQ_US\n"
    csv_two = "Settlement_Currency,Ticker,Extra_Note,Execution_ID,Unit_Price,Executed_Units,Trading_Desk\nCAD,RY,n,SHARED,20,2,EQ_CA\n"
    registry_path = build_registry(tmp_path, [
        ("GENERIC_TEST_SOURCE", csv_one, generic_config("GENERIC_TEST_SOURCE")),
        ("GENERIC_TEST_SOURCE_2", csv_two, generic_config("GENERIC_TEST_SOURCE_2")),
    ])
    result = process_registry_sources(registry_path)

    assert len(result["published"]) == 2
    assert not result["quarantined"] and not result["excluded"]
    assert {r["source_system"] for r in result["published"]} == {"GENERIC_TEST_SOURCE", "GENERIC_TEST_SOURCE_2"}


def test_mapping_change_alters_canonical_output(tmp_path):
    from trade_data_product.pipeline import process_registry_sources

    csv_text = "Settlement_Currency,Ticker,Extra_Note,Execution_ID,Unit_Price,Executed_Units,Trading_Desk\nUSD,AAPL,n,M1,5,3,EQ_US\n"

    base = process_registry_sources(build_registry(tmp_path / "base", [("GENERIC_TEST_SOURCE", csv_text, generic_config())]))
    swapped = process_registry_sources(build_registry(
        tmp_path / "swapped",
        [("GENERIC_TEST_SOURCE", csv_text, generic_config(units_column="Unit_Price", price_column="Executed_Units"))],
    ))

    assert (base["published"][0]["units"], base["published"][0]["price"]) == (Decimal("3"), Decimal("5"))
    assert (swapped["published"][0]["units"], swapped["published"][0]["price"]) == (Decimal("5"), Decimal("3"))
    assert base["published"][0]["trade_value"] == swapped["published"][0]["trade_value"] == Decimal("15")


def test_changed_config_bytes_are_rejected_by_registry_processing(tmp_path):
    from trade_data_product.pipeline import process_registry_sources
    from trade_data_product.registry import RegistryValidationError

    csv_text = "Settlement_Currency,Ticker,Extra_Note,Execution_ID,Unit_Price,Executed_Units,Trading_Desk\nUSD,AAPL,n,M1,5,3,EQ_US\n"
    registry_path = build_registry(tmp_path, [("GENERIC_TEST_SOURCE", csv_text, generic_config())])
    config_path = tmp_path / "config/approved/GENERIC_TEST_SOURCE.json"
    config_path.write_text(config_path.read_text(encoding="utf-8") + "\n", encoding="utf-8")

    with pytest.raises(RegistryValidationError, match="fingerprint mismatch"):
        process_registry_sources(registry_path)


def test_missing_required_column_and_ambiguous_headers_fail_controlled(tmp_path):
    missing = tmp_path / "missing.csv"
    missing.write_text("Trade_ID,Book\nT1,EQ_US\n", encoding="utf-8")
    with pytest.raises(SourceStructureError, match="missing required columns: Price"):
        list(read_source_csv(missing, "GENERIC_TEST_SOURCE", ["Trade_ID", "Book", "Price"]))

    blank = tmp_path / "blank.csv"
    blank.write_text("Trade_ID,,Book\nT1,x,EQ_US\n", encoding="utf-8")
    with pytest.raises(SourceStructureError, match="empty or ambiguous header"):
        profile_source_csv(blank, ("Trade_ID", "Book"))

    unterminated = tmp_path / "unterminated.csv"
    unterminated.write_text('Trade_ID,Book\n"T1,EQ_US\n', encoding="utf-8")
    with pytest.raises(SourceStructureError):
        profile_source_csv(unterminated, ("Trade_ID", "Book"))


def test_required_columns_are_mandatory_for_adapter(tmp_path):
    source = tmp_path / "x.csv"
    source.write_text("Trade_ID\nT1\n", encoding="utf-8")
    with pytest.raises(TypeError):
        list(read_source_csv(source, "SOURCE_A"))


def test_malformed_required_columns_produce_controlled_findings():
    from trade_data_product.registry import validate_source_config

    for malformed in ([["nested"]], [{"a": 1}], [1, 2], "Trade_ID", {"a": "b"}, [], ["A", "A"], [""]):
        config = generic_config()
        config["structure"] = {"required_columns": malformed}
        findings = validate_source_config(config)
        assert any("required_columns" in finding for finding in findings), malformed


def test_exact_financial_utilities_edge_cases():
    from decimal import InvalidOperation
    from trade_data_product.financial import exact_abs, exact_sum

    # mixed exponents and cancellation are exact
    assert exact_sum([Decimal("1E+30"), Decimal("1E-30"), Decimal("-1E+30")]) == Decimal("1E-30")
    assert exact_sum([Decimal("0.1"), Decimal("0.2")]) == Decimal("0.3")
    assert exact_sum([Decimal("-5.5"), Decimal("5.5")]) == Decimal("0.0")
    assert exact_sum([]) == Decimal("0")
    # signed values and absolute values
    assert exact_abs(Decimal("-12345678901234567890.123456789")) == Decimal("12345678901234567890.123456789")
    assert exact_multiply(Decimal("-2.5"), Decimal("4")) == Decimal("-10.0")
    # nonfinite and arithmetic failure are controlled
    for bad in (Decimal("NaN"), Decimal("Infinity")):
        with pytest.raises(InvalidOperation):
            exact_sum([Decimal("1"), bad])
        with pytest.raises(InvalidOperation):
            exact_abs(bad)
        with pytest.raises(InvalidOperation):
            exact_multiply(bad, Decimal("1"))
    with pytest.raises(Exception):
        exact_multiply(Decimal("9.9E+999999999"), Decimal("9.9E+999999999"))


def test_arithmetic_failure_quarantines_record_without_losing_it():
    from trade_data_product.quality import evaluate_record

    candidate = transform_source_record({
        "source_system": "SOURCE_A", "Trade_ID": "T1", "Book": "EQ_US", "Instrument": "AAPL",
        "Quantity": "9.9E+999999999", "Price": "9.9E+999999999", "Currency": "USD", "__source_ordinal": 1,
    }, source_a_config())

    assert candidate["trade_value"] is None
    assert "__trade_value_error" in candidate
    _, disposition = evaluate_record(candidate)
    assert disposition == "Quarantined"


def test_baseline_published_identities_and_exact_trade_values():
    result = process_sources("reference/source_data/source_a.csv", "reference/source_data/source_b.csv")

    published = {(r["source_system"], r["trade_id"]): r for r in result["published"]}
    expected_a = {
        "T001": "18550.00", "T002": "84000.00", "T003": "45000.00", "T004": "600.00", "T005": "21630.00",
        "T006": "10537.50", "T007": "7408.00", "T008": "10518.00", "T009": "2040.00", "T010": "12750.00",
        "T012": "11737.50", "T013": "14735.00", "T015": "13240.00", "T016": "1920.00", "T017": "17050.00",
        "T018": "3915.00", "T019": "9750.00",
    }
    expected_b = {
        "TX100": "375.00", "TX101": "45000.00", "TX102": "27900.00", "TX103": "15800.00", "TX104": "17800.00",
        "TX105": "1712.50", "TX106": "33560.00", "TX107": "8313.75", "TX108": "14100.00", "TX109": "11667.50",
        "TX111": "2910.00", "TX114": "7860.00", "TX115": "11620.00", "TX116": "684.00", "TX117": "6510.00",
    }
    assert set(published) == {("SOURCE_A", k) for k in expected_a} | {("SOURCE_B", k) for k in expected_b}
    for (source, trade_id), record in published.items():
        expected = (expected_a if source == "SOURCE_A" else expected_b)[trade_id]
        assert record["trade_value"] == Decimal(expected)

    # every input record has exactly one disposition and every finding agrees with it
    all_records = result["published"] + result["quarantined"] + result["excluded"]
    keys = {(r["source_system"], r["__source_ordinal"]) for r in all_records}
    assert len(all_records) == len(keys) == result["input_count"] == 40
    disposition_by_key = {(r["source_system"], r["__source_ordinal"]): r["__final_disposition"] for r in all_records}
    for finding in result["findings"]:
        assert finding["final_disposition"] == disposition_by_key[(finding["source_system"], finding["source_ordinal"])]
