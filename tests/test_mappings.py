import json

import pytest

from trade_data_product.mappings import load_approved_mapping, load_schema, validate_mapping_config


def test_canonical_schema_contract():
    schema = load_schema("config/canonical_schema.json")

    assert schema["uniqueness_key"] == ["source_system", "trade_id"]
    assert "units" in schema["fields"]
    assert "quantity" not in schema["fields"]
    assert set(schema["output_columns"]) == set(schema["fields"])


def test_mapping_validation_accepts_complete_approved_config(tmp_path):
    config = {
        "status": "approved",
        "mappings": {
            "SOURCE_A": {
                "Trade_ID": "trade_id", "Book": "book", "Instrument": "instrument",
                "Quantity": "units", "Price": "price", "Currency": "currency",
            },
            "SOURCE_B": {
                "Transaction_Ref": "trade_id", "Portfolio": "book", "Security": "instrument",
                "Units": "units", "Trade_Price": "price", "CCY": "currency",
            },
        },
    }

    assert validate_mapping_config(config) == []


def test_mapping_loader_rejects_pending_approved_config(tmp_path):
    path = tmp_path / "mapping.json"
    path.write_text(json.dumps({"status": "pending", "mappings": {}}), encoding="utf-8")

    with pytest.raises(ValueError, match="not approved"):
        load_approved_mapping(path)
