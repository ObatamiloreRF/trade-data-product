import json

import pytest

from trade_data_product.ai_onboarding import load_proposal, save_proposal


def proposed_config(status="proposed"):
    return {
        "proposal_id": "MAP-001",
        "status": status,
        "mappings": {
            "SOURCE_A": {
                "Trade_ID": "trade_id", "Book": "book", "Instrument": "instrument",
                "Quantity": "quantity", "Price": "price", "Currency": "currency",
            },
            "SOURCE_B": {
                "Transaction_Ref": "trade_id", "Portfolio": "book", "Security": "instrument",
                "Units": "quantity", "Trade_Price": "price", "CCY": "currency",
            },
        },
    }


def test_save_and_load_mapping_proposal(tmp_path):
    path = tmp_path / "proposal.json"
    save_proposal(path, proposed_config())

    loaded = load_proposal(path)
    assert loaded["proposal_id"] == "MAP-001"
    assert loaded["status"] == "proposed"


def test_proposal_must_have_proposal_id(tmp_path):
    proposal = proposed_config()
    proposal.pop("proposal_id")

    with pytest.raises(ValueError, match="proposal_id"):
        save_proposal(tmp_path / "proposal.json", proposal)
