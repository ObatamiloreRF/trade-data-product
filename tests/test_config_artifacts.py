import json

from trade_data_product.ai_onboarding import load_proposal
from trade_data_product.mappings import validate_mapping_config


def test_proposed_mapping_artifact_is_approved():
    proposal = load_proposal("config/proposed/source_mapping_proposal.json")

    assert proposal["status"] == "approved"
    assert proposal["human_decision"]["status"] == "approved"


def test_operational_mapping_is_approved():
    with open("config/approved/mappings.json", encoding="utf-8") as handle:
        config = json.load(handle)

    assert validate_mapping_config(config) == []
    assert config["approval_status"] == "approved"
