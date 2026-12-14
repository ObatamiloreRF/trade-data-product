from pathlib import Path

import pytest

from trade_data_product.approval import (
    ApprovalValidationError,
    configuration_fingerprint,
    verify_approved_configuration,
)
from trade_data_product.json_utils import DuplicateJSONKeyError, load_json_strict
from trade_data_product.mappings import load_schema
from trade_data_product.registry import load_registry, load_source_config
from trade_data_product.workspace import WorkspaceInitializationError, initialize_workspace


def test_duplicate_json_key_is_rejected(tmp_path):
    path = tmp_path / "duplicate.json"
    path.write_text('{"outer":{"value":1,"value":2}}', encoding="utf-8")

    with pytest.raises(DuplicateJSONKeyError):
        load_json_strict(path)


def test_invalid_json_syntax_is_rejected(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text('{"value":', encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid JSON syntax"):
        load_json_strict(path)


def test_canonical_schema_uses_units():
    schema = load_schema("config/canonical_schema.json")

    assert "units" in schema["fields"]
    assert "quantity" not in schema["fields"]
    assert schema["output_columns"] == ["trade_id", "source_system", "book", "instrument", "units", "price", "currency", "trade_value"]


def test_a_b_source_configs_and_registry_load():
    registry = load_registry("config/registry.json")

    assert set(registry["sources"]) == {"SOURCE_A", "SOURCE_B"}
    load_source_config("config/approved/source_a.json")
    load_source_config("config/approved/source_b.json")


def test_approval_fingerprint_matches_exact_config_bytes():
    result = verify_approved_configuration(
        "config/approved/source_a.json",
        "evidence/approvals/a_b_baseline.json",
        "SOURCE_A",
    )

    assert result["configuration_fingerprint"] == configuration_fingerprint(
        "config/approved/source_a.json"
    )


def test_formatting_change_invalidates_approval(tmp_path):
    original = Path("config/approved/source_b.json").read_bytes()
    copied = tmp_path / "source_b.json"
    copied.write_bytes(original)

    copied.write_text(copied.read_text(encoding="utf-8").replace("  \"source_identity\"", "\t\"source_identity\"", 1), encoding="utf-8")

    with pytest.raises(ApprovalValidationError, match="fingerprint mismatch"):
        verify_approved_configuration(
            copied,
            "evidence/approvals/a_b_baseline.json",
            "SOURCE_B",
        )


def test_workspace_initialization_refuses_existing_content(tmp_path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (workspace / "keep.txt").write_text("preserve", encoding="utf-8")

    with pytest.raises(WorkspaceInitializationError, match="Refusing"):
        initialize_workspace(workspace, template_root=".")


def test_workspace_initialization_creates_isolated_structure(tmp_path):
    workspace = tmp_path / "clean-workspace"

    result = initialize_workspace(workspace, template_root=".")

    assert result["initialized"] is True
    assert (workspace / "data/operational/source_a.csv").is_file()
    assert (workspace / "config/approved").is_dir()


def test_known_source_configuration_fingerprints():
    assert configuration_fingerprint("config/approved/source_a.json") == "acf19bf8ce74ee636df54102baf531c0d92dacc7c228241cfe30368570e10028"
    assert configuration_fingerprint("config/approved/source_b.json") == "5c935c53c14a54563c5b67cce240023ace125446d086b3ad6bb34956affb6630"


def test_semantic_configuration_change_invalidates_approval(tmp_path):
    original = Path("config/approved/source_a.json").read_text(encoding="utf-8")
    changed = original.replace('"target": "trade_id"', '"target": "instrument"', 1)
    copied = tmp_path / "source_a.json"
    copied.write_text(changed, encoding="utf-8")

    with pytest.raises(ApprovalValidationError, match="fingerprint mismatch"):
        verify_approved_configuration(copied, "evidence/approvals/a_b_baseline.json", "SOURCE_A")


def test_missing_template_failure(tmp_path):
    with pytest.raises(WorkspaceInitializationError, match="Missing baseline templates"):
        initialize_workspace(tmp_path / "workspace", template_root=tmp_path / "missing")


def test_two_initialized_workspaces_are_isolated(tmp_path):
    first = initialize_workspace(tmp_path / "first", template_root=".")
    second = initialize_workspace(tmp_path / "second", template_root=".")

    first_registry = load_registry(Path(first["workspace"]) / "config/registry.json")
    second_registry = load_registry(Path(second["workspace"]) / "config/registry.json")

    assert set(first_registry["sources"]) == {"SOURCE_A", "SOURCE_B"}
    assert set(second_registry["sources"]) == {"SOURCE_A", "SOURCE_B"}
    assert first["source_record_counts"] == {"SOURCE_A": 20, "SOURCE_B": 20}
    assert second["source_record_counts"] == {"SOURCE_A": 20, "SOURCE_B": 20}

    first_a = Path(first["workspace"]) / "data/operational/source_a.csv"
    second_a = Path(second["workspace"]) / "data/operational/source_a.csv"
    original_a = Path("reference/source_data/source_a.csv")

    first_a.write_text(first_a.read_text(encoding="utf-8") + "MODIFIED,EQ_US,TEST,1,1,USD\n", encoding="utf-8")

    assert second_a.read_bytes() == original_a.read_bytes()
    assert second_a.read_bytes() != first_a.read_bytes()


def test_invalid_json_constants_are_rejected(tmp_path):
    from trade_data_product.json_utils import load_json_strict_bytes

    for constant in ("NaN", "Infinity", "-Infinity"):
        path = tmp_path / f"{constant}.json"
        path.write_text('{"value":' + constant + '}', encoding="utf-8")
        with pytest.raises(ValueError, match="Nonstandard JSON constant"):
            load_json_strict(path)
        with pytest.raises(ValueError, match="Nonstandard JSON constant"):
            load_json_strict_bytes(('{"value":' + constant + '}').encode("utf-8"))


def test_missing_and_contradictory_approval_evidence_is_rejected():
    from trade_data_product.approval import validate_approval_evidence

    missing = {
        "approval_status": "approved",
        "approval_context": "",
        "human_decision": {"status": "approved", "reviewed_by": "Human developer", "rejection": None},
        "deterministic_validation": {"status": "approved_baseline_verified", "configuration_bytes_verified": True},
    }
    assert any("approval_context" in finding for finding in validate_approval_evidence(missing))

    contradictory = {
        "approval_status": "approved",
        "approval_context": "Baseline",
        "configurations": {
            "SOURCE_A": {"configuration_id": "SOURCE_A_APPROVED_1", "configuration_fingerprint": "a" * 64}
        },
        "human_decision": {"status": "rejected", "reviewed_by": "Human developer", "rejection": "No"},
        "deterministic_validation": {"status": "failed", "configuration_bytes_verified": False},
    }
    findings = validate_approval_evidence(contradictory)
    assert any("human_decision.status" in finding for finding in findings)
    assert any("deterministic_validation.status" in finding for finding in findings)


def test_source_configuration_missing_duplicate_and_unsupported_validation():
    from trade_data_product.registry import validate_source_config

    valid = {
        "source_identity": "TEST",
        "configuration_id": "TEST_1",
        "configuration_version": "1",
        "structure": {"required_columns": ["ID", "Book", "Instrument", "Units", "Price", "Currency"]},
        "mappings": {
            "ID": {"target": "trade_id", "transformations": ["trim_outer_whitespace"]},
            "Book": {"target": "book", "transformations": ["trim_outer_whitespace"]},
            "Instrument": {"target": "instrument", "transformations": ["trim_outer_whitespace"]},
            "Units": {"target": "units", "transformations": ["parse_exact_decimal"]},
            "Price": {"target": "price", "transformations": ["parse_exact_decimal"]},
            "Currency": {"target": "currency", "transformations": ["trim_outer_whitespace", "uppercase_currency", "validate_supported_currency"]},
        },
        "supported_validation_rules": {"supported_currencies": ["USD", "CAD", "GBP", "EUR"]},
        "derived_fields": {"source_system": "TEST", "trade_value": "units * price"},
    }
    assert validate_source_config(valid) == []

    legacy_participation_flag = dict(valid)
    legacy_participation_flag["required_source"] = True
    assert any("Unsupported source configuration property: required_source" in finding for finding in validate_source_config(legacy_participation_flag))

    missing = dict(valid)
    missing["mappings"] = {"ID": valid["mappings"]["ID"]}
    assert any("Missing required mappings" in finding for finding in validate_source_config(missing))

    duplicate = dict(valid)
    duplicate["mappings"] = dict(valid["mappings"])
    duplicate["mappings"]["Duplicate"] = {"target": "trade_id", "transformations": ["trim_outer_whitespace"]}
    duplicate["structure"] = {"required_columns": ["ID", "Units", "Price", "Currency", "Duplicate"]}
    assert any("Duplicate canonical targets" in finding or "Mapped source columns" in finding for finding in validate_source_config(duplicate))

    unsupported = dict(valid)
    unsupported["mappings"] = dict(valid["mappings"])
    unsupported["mappings"]["Currency"] = {"target": "currency", "transformations": ["custom_transform"]}
    assert any("Unsupported transformation" in finding for finding in validate_source_config(unsupported))


def test_registry_missing_properties_duplicate_identity_and_status():
    from trade_data_product.registry import validate_registry

    duplicate = {
        "registry_version": "1",
        "sources": {
            "SOURCE_A": {"source_identity": "SOURCE_A", "input_file": "a.csv", "required": True, "configuration_file": "a.json", "approval_evidence_file": "a-evidence.json", "operational_status": "approved"},
            "SOURCE_B": {"source_identity": "SOURCE_A", "input_file": "b.csv", "required": True, "configuration_file": "b.json", "approval_evidence_file": "b-evidence.json", "operational_status": "approved"},
        },
    }
    findings = validate_registry(duplicate, ".")
    assert any("Duplicate source identity" in finding for finding in findings)

    missing = {"sources": {"SOURCE_A": {"source_identity": "SOURCE_A"}}}
    findings = validate_registry(missing, ".")
    assert any("registry_version" in finding for finding in findings)
    assert any("missing" in finding.lower() or "required" in finding.lower() for finding in findings)
