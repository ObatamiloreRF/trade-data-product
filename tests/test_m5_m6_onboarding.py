import copy
import json
import os
from decimal import Decimal
from pathlib import Path

import pytest

from trade_data_product.approval import verify_approved_configuration
from trade_data_product.cli import main
from trade_data_product.onboarding import (
    OnboardingError, profile_dataset, register_decision, trial_candidate, validate_candidate,
)
from trade_data_product.profiling import SourceStructureError
from trade_data_product.publication import file_sha256
from trade_data_product.registry import RegistryValidationError
from trade_data_product.snapshot import WriterLockError, read_active_manifest, writer_lock
from trade_data_product.workflow import run_workflow_a
from trade_data_product.workspace import initialize_workspace

SID = "GENERIC_TEST_SOURCE"
REVIEWER = "Test fixture reviewer"

# Synthetic development fixture: different column names/order, an extra column, signed units,
# and one record each for zero units, unsupported currency, missing identifier and an equivalent duplicate.
GENERIC_CSV = (
    "Deal_Ref,Desk,Ticker,Executed_Qty,Exec_Price,Ccy,Notes\n"
    "G1,EQ_US,AAPL,10,100.50,usd,first\n"
    "G2,EQ_UK,VOD,-5,2.00,GBP,sell\n"
    "G3,EQ_US,MSFT,0,10,USD,zero units\n"
    "G4,EQ_CA,RY,3,5,XYZ,bad currency\n"
    "G5,EQ_US,AMD,1,1,USD,original\n"
    "G5,EQ_US,AMD,1,1,USD,redundant copy\n"
    ",EQ_US,TSLA,1,1,USD,missing identifier\n"
)


def generic_config(source_id=SID, units_column="Executed_Qty", price_column="Exec_Price"):
    return {
        "source_identity": source_id,
        "configuration_id": f"{source_id}_PROPOSED_1",
        "configuration_version": "1",
        "structure": {"required_columns": ["Deal_Ref", "Desk", "Ticker", "Executed_Qty", "Exec_Price", "Ccy"]},
        "mappings": {
            "Deal_Ref": {"target": "trade_id", "transformations": ["trim_outer_whitespace"]},
            "Desk": {"target": "book", "transformations": ["trim_outer_whitespace"]},
            "Ticker": {"target": "instrument", "transformations": ["trim_outer_whitespace"]},
            units_column: {"target": "units", "transformations": ["parse_exact_decimal"]},
            price_column: {"target": "price", "transformations": ["parse_exact_decimal"]},
            "Ccy": {"target": "currency", "transformations": ["trim_outer_whitespace", "uppercase_currency", "validate_supported_currency"]},
        },
        "supported_validation_rules": {"supported_currencies": ["USD", "CAD", "GBP", "EUR"]},
        "derived_fields": {"source_system": source_id, "trade_value": "units * price"},
    }


def generic_recommendation(source_id=SID):
    return {
        "proposal_id": f"{source_id}-PROPOSAL-1",
        "source_identity": source_id,
        "generated_by": "test fixture (no AI service used)",
        "authoring": "manual_or_alternative_ai",
        "status": "proposed",
        "proposed_configuration": f"config/proposed/{source_id}.json",
        "mapping_rationale": {
            "Deal_Ref": "Identifier column.", "Desk": "Book grouping.", "Ticker": "Traded instrument.",
            "Executed_Qty": "Signed traded units.", "Exec_Price": "Unit price.", "Ccy": "Trade currency.",
        },
        "cleansing_rules": ["Trim outer whitespace."],
        "transformations": ["parse_exact_decimal"],
        "validation_rules": ["Supported currencies only."],
        "uncertainties": ["Executed_Qty sign convention is inferred from negative values."],
        "clarification_questions": ["Confirm Executed_Qty is signed units."],
        "unsupported_conditions": [],
        "verification_recommendations": ["Check the zero-quantity row is quarantined."],
    }


@pytest.fixture
def workspace(tmp_path):
    root = tmp_path / "ws"
    initialize_workspace(root, template_root=".")
    return root


def write_json(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def prepare(ws, tmp_path, config=None, recommendation=None, csv_text=GENERIC_CSV, source_id=SID):
    supplied = tmp_path / f"supplied_{source_id}.csv"
    supplied.write_text(csv_text, encoding="utf-8")
    profile_dataset(ws, supplied, source_id)
    write_json(ws / f"config/proposed/{source_id}.json", config or generic_config(source_id))
    write_json(ws / f"evidence/ai/{source_id}/recommendation.json", recommendation or generic_recommendation(source_id))
    return supplied


def trial_ready(ws, tmp_path, **kwargs):
    prepare(ws, tmp_path, **kwargs)
    assert validate_candidate(ws, SID)["status"] == "passed"
    return trial_candidate(ws, SID)


def approve(ws, trial, **kwargs):
    kwargs.setdefault("clarifications", ["Fixture clarification: units are signed."])
    return register_decision(ws, SID, "approve", REVIEWER, trial["configuration_fingerprint"], **kwargs)


def registry_bytes(ws):
    return (ws / "config/registry.json").read_bytes()


def read_rows(path):
    import csv
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


# --- Profile -------------------------------------------------------------------

def test_profile_preserves_dataset_and_produces_unapproved_evidence(workspace, tmp_path):
    supplied = tmp_path / "supplied.csv"
    supplied.write_text(GENERIC_CSV, encoding="utf-8")
    original = supplied.read_bytes()
    registry_before = registry_bytes(workspace)

    profile = profile_dataset(workspace, supplied, SID)

    assert supplied.read_bytes() == original
    assert (workspace / "data/onboarding" / f"{SID}.csv").read_bytes() == original
    assert profile["approval_status"] == "unapproved"
    assert profile["record_count"] == 7
    assert profile["header"][0] == "Deal_Ref" and "Notes" in profile["header"]
    assert profile["columns"]["Deal_Ref"]["missing_count"] == 1
    assert profile["columns"]["Executed_Qty"]["numeric"]["negative_count"] == 1
    assert profile["columns"]["Executed_Qty"]["numeric"]["zero_count"] == 1
    assert "numeric" not in profile["columns"]["Ccy"]
    assert profile["canonical_contract"]["supported_currencies"] == ["USD", "CAD", "GBP", "EUR"]
    assert (workspace / f"evidence/trials/{SID}/profile.json").is_file()
    assert registry_bytes(workspace) == registry_before
    assert not (workspace / f"config/approved/{SID}.json").exists()
    assert profile_dataset(workspace, supplied, SID)["input_sha256"] == profile["input_sha256"]


def test_profile_rejects_unsafe_conflicting_registered_and_malformed_inputs(workspace, tmp_path):
    supplied = tmp_path / "supplied.csv"
    supplied.write_text(GENERIC_CSV, encoding="utf-8")
    for bad in ("../ESCAPE", "lower", "HAS SPACE", "A", ""):
        with pytest.raises(OnboardingError, match="Source identity"):
            profile_dataset(workspace, supplied, bad)
    with pytest.raises(OnboardingError, match="already registered"):
        profile_dataset(workspace, supplied, "SOURCE_A")

    profile_dataset(workspace, supplied, SID)
    other = tmp_path / "other.csv"
    other.write_text(GENERIC_CSV + "G9,EQ_US,AAPL,1,1,USD,x\n", encoding="utf-8")
    with pytest.raises(OnboardingError, match="different dataset"):
        profile_dataset(workspace, other, SID)

    duplicate_header = tmp_path / "dup.csv"
    duplicate_header.write_text("A,A\n1,2\n", encoding="utf-8")
    with pytest.raises(SourceStructureError):
        profile_dataset(workspace, duplicate_header, "BROKEN_SOURCE")
    assert not (workspace / "data/onboarding/BROKEN_SOURCE.csv").exists()
    with pytest.raises(FileNotFoundError):
        profile_dataset(workspace, tmp_path / "missing.csv", "MISSING_SOURCE")


# --- Validation ----------------------------------------------------------------

def _drop_units_mapping(config, rec):
    del config["mappings"]["Executed_Qty"]
    config["structure"]["required_columns"].remove("Executed_Qty")


def _unsupported_transformation(config, rec):
    config["mappings"]["Ticker"]["transformations"] = ["custom_python"]


def _duplicate_target(config, rec):
    config["mappings"]["Ticker"]["target"] = "book"


def _wrong_identity(config, rec):
    config["source_identity"] = "SOMETHING_ELSE"
    config["derived_fields"]["source_system"] = "SOMETHING_ELSE"


def _weakened_currency_rule(config, rec):
    config["supported_validation_rules"]["supported_currencies"] = ["USD", "CAD", "GBP", "EUR", "JPY"]


def _column_not_in_dataset(config, rec):
    config["structure"]["required_columns"][3] = "Missing_Column"
    config["mappings"]["Missing_Column"] = config["mappings"].pop("Executed_Qty")
    rec["mapping_rationale"]["Missing_Column"] = rec["mapping_rationale"].pop("Executed_Qty")


def _recommendation_claims_approval(config, rec):
    rec["status"] = "approved"
    rec["human_decision"] = {"status": "approved"}


def _recommendation_unsupported_condition(config, rec):
    rec["unsupported_conditions"] = ["Needs date arithmetic the engine does not support."]


def _recommendation_missing_rationale(config, rec):
    del rec["mapping_rationale"]["Ccy"]


def _recommendation_wrong_reference(config, rec):
    rec["proposed_configuration"] = "config/approved/GENERIC_TEST_SOURCE.json"


def _recommendation_missing_list(config, rec):
    del rec["uncertainties"]


def _recommendation_bad_authoring(config, rec):
    rec["authoring"] = "autonomous_agent"


@pytest.mark.parametrize("mutation,expected", [
    (_drop_units_mapping, "Missing required mappings"),
    (_unsupported_transformation, "Unsupported transformation"),
    (_duplicate_target, "Duplicate canonical targets"),
    (_wrong_identity, "does not match the onboarding source identity"),
    (_weakened_currency_rule, "supported_currencies must be exactly"),
    (_column_not_in_dataset, "Required columns are missing from the dataset: Missing_Column"),
    (_recommendation_claims_approval, "unsupported properties"),
    (_recommendation_claims_approval, "status must be proposed"),
    (_recommendation_unsupported_condition, "unsupported processing conditions"),
    (_recommendation_missing_rationale, "mapped source columns"),
    (_recommendation_wrong_reference, "proposed_configuration"),
    (_recommendation_missing_list, "uncertainties"),
    (_recommendation_bad_authoring, "authoring"),
])
def test_validation_rejects_invalid_candidates(workspace, tmp_path, mutation, expected):
    config, rec = generic_config(), generic_recommendation()
    mutation(config, rec)
    prepare(workspace, tmp_path, config=config, recommendation=rec)

    result = validate_candidate(workspace, SID)

    assert result["status"] == "failed"
    assert any(expected in finding for finding in result["findings"]), result["findings"]
    with pytest.raises(OnboardingError, match="Validation failed"):
        trial_candidate(workspace, SID)
    assert not (workspace / f"evidence/trials/{SID}/trial.json").exists()


def test_validation_rejects_malformed_and_missing_artifacts(workspace, tmp_path):
    prepare(workspace, tmp_path)
    proposed = workspace / f"config/proposed/{SID}.json"
    recommendation = workspace / f"evidence/ai/{SID}/recommendation.json"

    proposed.write_text('{"source_identity": "A", "source_identity": "B"}', encoding="utf-8")
    assert any("strict JSON" in f for f in validate_candidate(workspace, SID)["findings"])
    proposed.write_text("not json", encoding="utf-8")
    assert any("strict JSON" in f for f in validate_candidate(workspace, SID)["findings"])
    proposed.unlink()
    assert any("Proposed configuration not found" in f for f in validate_candidate(workspace, SID)["findings"])
    write_json(proposed, generic_config())
    recommendation.unlink()
    assert any("Structured recommendation not found" in f for f in validate_candidate(workspace, SID)["findings"])


def test_validation_records_result_against_exact_bytes(workspace, tmp_path):
    prepare(workspace, tmp_path)
    proposed = workspace / f"config/proposed/{SID}.json"

    result = validate_candidate(workspace, SID)

    assert result["status"] == "passed" and result["findings"] == []
    assert result["configuration_fingerprint"] == file_sha256(proposed)
    assert json.loads((workspace / f"evidence/trials/{SID}/validation.json").read_text(encoding="utf-8")) == result


# --- Trial ---------------------------------------------------------------------

def test_trial_uses_shared_engine_and_is_isolated(workspace, tmp_path):
    baseline = run_workflow_a(workspace)
    manifest_before = (workspace / "snapshots/active_manifest.json").read_bytes()
    registry_before = registry_bytes(workspace)
    approved_before = sorted(p.name for p in (workspace / "config/approved").iterdir())

    trial = trial_ready(workspace, tmp_path)

    assert baseline["status"] == "success"
    assert trial["status"] == "passed" and trial["stage1"] == trial["stage2"] == "passed"
    assert (trial["input_count"], trial["published_count"], trial["quarantined_count"], trial["excluded_count"],
            trial["unaccounted_count"]) == (7, 3, 3, 1, 0)
    assert trial["findings_by_rule"] == {"DQ-BOUNDARY": 1, "DQ-COMPLETE": 1, "DQ-CURRENCY": 1, "DQ-DUPLICATE": 1}
    expected_us = Decimal("10") * Decimal("100.50") + Decimal("1") * Decimal("1")
    expected_uk = Decimal("-5") * Decimal("2.00")
    assert {(r["book"], r["currency"]): (r["trade_count"], r["signed_traded_value"], r["gross_traded_value"])
            for r in trial["consumption"]} == {
        ("EQ_US", "USD"): ("2", str(expected_us), str(expected_us)),
        ("EQ_UK", "GBP"): ("1", str(expected_uk), str(abs(expected_uk))),
    }
    assert trial["review"]["proposal_id"] == f"{SID}-PROPOSAL-1"
    assert trial["outputs"].startswith(f"evidence/trials/{SID}/trial_outputs/")
    assert (workspace / trial["outputs"] / "canonical_trades.csv").is_file()

    assert (workspace / "snapshots/active_manifest.json").read_bytes() == manifest_before
    assert registry_bytes(workspace) == registry_before
    assert sorted(p.name for p in (workspace / "config/approved").iterdir()) == approved_before
    assert not (workspace / f"data/operational/{SID}.csv").exists()
    assert not (workspace / f"evidence/approvals/{SID}.json").exists()


def test_trial_failure_is_recorded_not_activated(workspace, tmp_path):
    prepare(workspace, tmp_path)
    assert validate_candidate(workspace, SID)["status"] == "passed"
    # Dataset change after validation but before trial: the trial revalidates and fails closed.
    dataset = workspace / f"data/onboarding/{SID}.csv"
    dataset.write_text("Deal_Ref,Desk\nG1,EQ_US\n", encoding="utf-8")

    with pytest.raises(OnboardingError, match="Required columns are missing"):
        trial_candidate(workspace, SID)


# --- Human decisions and registration -------------------------------------------

def assert_not_registered(ws, registry_before):
    assert registry_bytes(ws) == registry_before
    assert not (ws / f"config/approved/{SID}.json").exists()
    assert not (ws / f"evidence/approvals/{SID}.json").exists()
    assert not (ws / f"data/operational/{SID}.csv").exists()


def test_approval_refused_without_validation_and_trial_evidence(workspace, tmp_path):
    prepare(workspace, tmp_path)
    registry_before = registry_bytes(workspace)
    fingerprint = file_sha256(workspace / f"config/proposed/{SID}.json")

    with pytest.raises(OnboardingError, match="validation evidence is missing.*trial evidence is missing"):
        register_decision(workspace, SID, "approve", REVIEWER, fingerprint, ["clarified"])

    assert_not_registered(workspace, registry_before)


def test_approval_requires_exact_fingerprint_named_reviewer_and_clarification(workspace, tmp_path):
    trial = trial_ready(workspace, tmp_path)
    registry_before = registry_bytes(workspace)

    with pytest.raises(OnboardingError, match="approved fingerprint must equal"):
        register_decision(workspace, SID, "approve", REVIEWER, None, ["clarified"])
    with pytest.raises(OnboardingError, match="approved fingerprint must equal"):
        register_decision(workspace, SID, "approve", REVIEWER, "0" * 64, ["clarified"])
    with pytest.raises(OnboardingError, match="named human reviewer"):
        register_decision(workspace, SID, "approve", "  ", trial["configuration_fingerprint"], ["clarified"])
    with pytest.raises(OnboardingError, match="clarification questions"):
        register_decision(workspace, SID, "approve", REVIEWER, trial["configuration_fingerprint"], [])
    with pytest.raises(OnboardingError, match="Decision must be"):
        register_decision(workspace, SID, "maybe", REVIEWER, trial["configuration_fingerprint"])

    assert_not_registered(workspace, registry_before)


def test_modified_configuration_invalidates_validation_and_trial(workspace, tmp_path):
    trial = trial_ready(workspace, tmp_path)
    registry_before = registry_bytes(workspace)
    proposed = workspace / f"config/proposed/{SID}.json"
    original_fingerprint = trial["configuration_fingerprint"]

    config = generic_config()
    config["configuration_version"] = "2"
    write_json(proposed, config)
    new_fingerprint = file_sha256(proposed)
    assert new_fingerprint != original_fingerprint

    with pytest.raises(OnboardingError, match="approved fingerprint must equal"):
        register_decision(workspace, SID, "approve", REVIEWER, original_fingerprint, ["clarified"])
    with pytest.raises(OnboardingError, match="validation evidence is stale.*trial evidence is stale"):
        register_decision(workspace, SID, "approve", REVIEWER, new_fingerprint, ["clarified"])
    assert_not_registered(workspace, registry_before)

    retrial = trial_candidate(workspace, SID)
    assert retrial["configuration_fingerprint"] == new_fingerprint
    assert register_decision(workspace, SID, "approve", REVIEWER, new_fingerprint, ["clarified"])["outcome"] == "registered"


def test_changed_dataset_or_recommendation_after_trial_requires_new_trial(workspace, tmp_path):
    trial = trial_ready(workspace, tmp_path)
    registry_before = registry_bytes(workspace)
    recommendation = workspace / f"evidence/ai/{SID}/recommendation.json"
    changed = generic_recommendation()
    changed["uncertainties"].append("Added after the trial.")
    write_json(recommendation, changed)

    with pytest.raises(OnboardingError, match="stale"):
        approve(workspace, trial)
    assert_not_registered(workspace, registry_before)


def test_rejection_is_recorded_and_rejected_bytes_cannot_be_approved(workspace, tmp_path):
    trial = trial_ready(workspace, tmp_path)
    registry_before = registry_bytes(workspace)

    with pytest.raises(OnboardingError, match="requires a reason"):
        register_decision(workspace, SID, "reject", REVIEWER)
    rejection = register_decision(workspace, SID, "reject", REVIEWER, reason="Units semantics unresolved.")
    assert rejection["outcome"] == "not_registered"
    assert_not_registered(workspace, registry_before)
    with pytest.raises(OnboardingError, match="were rejected"):
        approve(workspace, trial)
    assert_not_registered(workspace, registry_before)

    log = json.loads((workspace / f"evidence/ai/{SID}/decisions.json").read_text(encoding="utf-8"))["decisions"]
    assert [entry["decision"] for entry in log] == ["rejected"]
    assert log[0]["reviewer"] == REVIEWER and log[0]["configuration_fingerprint"] == trial["configuration_fingerprint"]

    config = generic_config()
    config["configuration_version"] = "2"
    write_json(workspace / f"config/proposed/{SID}.json", config)
    revised = trial_candidate(workspace, SID)
    assert approve(workspace, revised)["outcome"] == "registered"


def test_rejected_proposal_never_enters_workflow_a(workspace, tmp_path):
    run_workflow_a(workspace)
    trial = trial_ready(workspace, tmp_path)
    register_decision(workspace, SID, "reject", REVIEWER, reason="Not acceptable.")

    report = run_workflow_a(workspace)

    assert report["summary"]["input_count"] == 40
    assert SID not in report["summary"]["sources"]
    assert trial["status"] == "passed"


def test_approved_registration_is_separate_verified_and_eligible_for_workflow_a(workspace, tmp_path):
    baseline = run_workflow_a(workspace)
    baseline_rows = [r for r in read_rows(workspace / baseline["snapshot_directory"] / "canonical_trades.csv")]
    trial = trial_ready(workspace, tmp_path)

    result = approve(workspace, trial)

    fingerprint = trial["configuration_fingerprint"]
    proposed, approved = workspace / f"config/proposed/{SID}.json", workspace / f"config/approved/{SID}.json"
    assert result["outcome"] == "registered"
    assert approved.read_bytes() == proposed.read_bytes() and file_sha256(approved) == fingerprint
    assert fingerprint not in approved.read_text(encoding="utf-8")
    assert (workspace / f"data/operational/{SID}.csv").read_bytes() == (workspace / f"data/onboarding/{SID}.csv").read_bytes()

    evidence = json.loads((workspace / f"evidence/approvals/{SID}.json").read_text(encoding="utf-8"))
    assert evidence["configuration_fingerprint"] == fingerprint
    assert evidence["human_decision"]["reviewed_by"] == REVIEWER
    assert evidence["human_decision"]["clarifications"] == ["Fixture clarification: units are signed."]
    assert evidence["proposal_reference"]["proposal_id"] == f"{SID}-PROPOSAL-1"
    assert evidence["deterministic_validation"]["trial_summary"]["published_count"] == 3
    assert verify_approved_configuration(approved, workspace / f"evidence/approvals/{SID}.json", SID)["configuration_fingerprint"] == fingerprint
    registry = json.loads(registry_bytes(workspace))
    assert set(registry["sources"]) == {"SOURCE_A", "SOURCE_B", SID}
    assert registry["sources"][SID]["required"] is True and registry["sources"][SID]["operational_status"] == "approved"
    assert [e["decision"] for e in json.loads((workspace / f"evidence/ai/{SID}/decisions.json").read_text(encoding="utf-8"))["decisions"]] == ["approved"]

    report = run_workflow_a(workspace)

    assert report["status"] == "success", report
    summary = report["summary"]
    assert (summary["input_count"], summary["published_count"], summary["quarantined_count"], summary["excluded_count"],
            summary["unaccounted_count"]) == (47, 35, 10, 2, 0)
    assert summary["sources"][SID]["configuration_fingerprint"] == fingerprint
    rows = read_rows(workspace / report["snapshot_directory"] / "canonical_trades.csv")
    assert [r for r in rows if r["source_system"] in ("SOURCE_A", "SOURCE_B")] == baseline_rows
    new_rows = [r for r in rows if r["source_system"] == SID]
    assert sorted(r["trade_id"] for r in new_rows) == ["G1", "G2", "G5"]
    trial_rows = read_rows(workspace / trial["outputs"] / "canonical_trades.csv")
    assert trial_rows == new_rows

    groups = {(r["book"], r["currency"]): r for r in read_rows(workspace / report["snapshot_directory"] / "consumption_book_currency.csv")}
    assert groups[("EQ_US", "USD")]["trade_count"] == "18"
    assert groups[("EQ_US", "USD")]["signed_traded_value"] == str(Decimal("365904.75") + Decimal("1005.00") + Decimal("1"))
    assert groups[("EQ_UK", "GBP")]["signed_traded_value"] == str(Decimal("10241.50") + Decimal("-10.00"))
    assert groups[("EQ_UK", "GBP")]["gross_traded_value"] == str(Decimal("10241.50") + Decimal("10.00"))
    assert groups[("EQ_CA", "CAD")]["trade_count"] == "6"


def test_registered_source_is_not_registered_twice(workspace, tmp_path):
    trial = trial_ready(workspace, tmp_path)
    approve(workspace, trial)
    registry_before = registry_bytes(workspace)

    with pytest.raises(OnboardingError, match="already registered"):
        approve(workspace, trial)
    with pytest.raises(OnboardingError, match="already registered"):
        profile_dataset(workspace, workspace / f"data/onboarding/{SID}.csv", SID)
    assert registry_bytes(workspace) == registry_before


def test_runtime_uses_only_approved_bytes(workspace, tmp_path):
    trial = trial_ready(workspace, tmp_path)
    approve(workspace, trial)
    assert run_workflow_a(workspace)["status"] == "success"

    proposed = workspace / f"config/proposed/{SID}.json"
    config = generic_config(units_column="Exec_Price", price_column="Executed_Qty")
    write_json(proposed, config)
    after_proposal_edit = run_workflow_a(workspace)
    assert after_proposal_edit["status"] == "success"
    assert after_proposal_edit["summary"]["sources"][SID]["configuration_fingerprint"] == trial["configuration_fingerprint"]

    manifest_before = (workspace / "snapshots/active_manifest.json").read_bytes()
    approved = workspace / f"config/approved/{SID}.json"
    approved.write_text(approved.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    tampered = run_workflow_a(workspace)
    assert tampered["status"] == "failed" and tampered["failed_stage"] == "registry"
    assert "fingerprint mismatch" in tampered["error"]
    assert (workspace / "snapshots/active_manifest.json").read_bytes() == manifest_before


def test_registration_failure_rolls_back_every_artifact(workspace, tmp_path, monkeypatch):
    trial = trial_ready(workspace, tmp_path)
    registry_before = registry_bytes(workspace)
    real_replace = os.replace

    def failing_replace(source, destination):
        if str(destination).endswith("registry.json"):
            raise OSError("simulated registry commit failure")
        return real_replace(source, destination)

    monkeypatch.setattr(os, "replace", failing_replace)
    with pytest.raises(OSError, match="simulated registry commit failure"):
        approve(workspace, trial)
    monkeypatch.undo()

    assert_not_registered(workspace, registry_before)
    assert not (workspace / "config/registry.json.tmp").exists()
    assert not (workspace / f"evidence/ai/{SID}/decisions.json").exists()
    assert approve(workspace, trial)["outcome"] == "registered"


def test_registration_waits_for_the_writer_lock(workspace, tmp_path):
    trial = trial_ready(workspace, tmp_path)
    registry_before = registry_bytes(workspace)

    with writer_lock(workspace):
        with pytest.raises(WriterLockError):
            approve(workspace, trial)

    assert_not_registered(workspace, registry_before)


def test_onboarding_failure_does_not_disturb_active_snapshot(workspace, tmp_path):
    run_workflow_a(workspace)
    manifest_before = (workspace / "snapshots/active_manifest.json").read_bytes()
    config = generic_config()
    del config["mappings"]["Ccy"]
    prepare(workspace, tmp_path, config=config)

    assert validate_candidate(workspace, SID)["status"] == "failed"
    assert (workspace / "snapshots/active_manifest.json").read_bytes() == manifest_before
    assert run_workflow_a(workspace)["summary"]["input_count"] == 40


# --- CLI ------------------------------------------------------------------------

def test_cli_workflow_b_end_to_end(tmp_path, capsys):
    ws = tmp_path / "cli-ws"
    supplied = tmp_path / "supplied.csv"
    supplied.write_text(GENERIC_CSV, encoding="utf-8")
    assert main(["init", str(ws), "--template-root", "."]) == 0
    capsys.readouterr()

    assert main(["profile", str(ws), str(supplied), "--source-id", SID]) == 0
    out = capsys.readouterr().out
    assert "7 records, 7 columns" in out and "preserved unchanged" in out

    assert main(["validate", str(ws), "--source-id", SID]) == 1
    assert "Validation failed" in capsys.readouterr().out
    assert main(["trial", str(ws), "--source-id", SID]) == 1
    assert "Validation failed; trial not executed" in capsys.readouterr().err

    write_json(ws / f"config/proposed/{SID}.json", generic_config())
    write_json(ws / f"evidence/ai/{SID}/recommendation.json", generic_recommendation())
    assert main(["validate", str(ws), "--source-id", SID]) == 0
    capsys.readouterr()
    assert main(["trial", str(ws), "--source-id", SID]) == 0
    out = capsys.readouterr().out
    fingerprint = file_sha256(ws / f"config/proposed/{SID}.json")
    assert "Input 7 | Published 3 | Quarantined 3 | Excluded 1 | Unaccounted 0" in out
    assert "nothing was registered or activated" in out
    assert f"--approve-fingerprint {fingerprint}" in out and "Confirm Executed_Qty is signed units." in out

    assert main(["register", str(ws), "--source-id", SID, "--decision", "approve", "--reviewer", REVIEWER]) == 1
    assert "approved fingerprint must equal" in capsys.readouterr().err
    assert main(["register", str(ws), "--source-id", SID, "--decision", "approve", "--reviewer", REVIEWER,
                 "--approve-fingerprint", fingerprint, "--clarification", "Units are signed."]) == 0
    assert f"Registered {SID}" in capsys.readouterr().out

    assert main(["run", str(ws)]) == 0
    assert "Input 47 | Published 35 | Quarantined 10 | Excluded 2 | Unaccounted 0" in capsys.readouterr().out


def test_cli_reject_and_error_paths(tmp_path, capsys):
    ws = tmp_path / "cli-ws"
    main(["init", str(ws), "--template-root", "."])
    capsys.readouterr()

    assert main(["profile", str(ws), str(tmp_path / "missing.csv"), "--source-id", SID]) == 1
    assert "profile failed" in capsys.readouterr().err
    assert main(["profile", str(tmp_path), str(tmp_path / "missing.csv"), "--source-id", SID]) == 1
    assert "Not an operational workspace" in capsys.readouterr().err

    prepare(ws, tmp_path)
    assert main(["register", str(ws), "--source-id", SID, "--decision", "reject", "--reviewer", REVIEWER]) == 1
    assert "requires a reason" in capsys.readouterr().err
    assert main(["register", str(ws), "--source-id", SID, "--decision", "reject", "--reviewer", REVIEWER, "--reason", "Unclear units"]) == 0
    assert "source was not registered" in capsys.readouterr().out


# --- M6 readiness: workspace isolation, prompt and documented interface ---------

def test_workspaces_are_isolated_and_completed_evidence_is_preserved(tmp_path):
    reference = {name: file_sha256(name) for name in (
        "reference/source_data/source_a.csv", "reference/source_data/source_b.csv",
        "config/approved/source_a.json", "config/approved/source_b.json", "evidence/approvals/a_b_baseline.json", "config/registry.json")}
    completed, clean = tmp_path / "completed", tmp_path / "clean"
    initialize_workspace(completed, template_root=".")
    trial = trial_ready(completed, tmp_path)
    approve(completed, trial)
    run_workflow_a(completed)
    initialize_workspace(clean, template_root=".")

    assert set(json.loads(registry_bytes(clean))["sources"]) == {"SOURCE_A", "SOURCE_B"}
    assert not (clean / f"evidence/ai/{SID}").exists() and not (clean / f"evidence/trials/{SID}").exists()
    assert not (clean / f"config/approved/{SID}.json").exists()
    assert run_workflow_a(clean)["summary"]["input_count"] == 40
    assert run_workflow_a(completed)["summary"]["input_count"] == 47
    assert (completed / f"evidence/ai/{SID}/decisions.json").is_file()
    assert read_active_manifest(clean)["summary"]["published_count"] == 32
    assert {name: file_sha256(name) for name in reference} == reference
    with pytest.raises(Exception, match="Refusing to overwrite"):
        initialize_workspace(completed, template_root=".")


def test_copilot_prompt_documents_workflow_b_and_forbids_self_approval():
    prompt = Path(".github/prompts/onboard-source.prompt.md").read_text(encoding="utf-8")

    assert prompt.startswith("---\n") and "description:" in prompt
    for command in ("profile", "validate", "trial"):
        assert f"python -m trade_data_product {command}" in prompt
    assert "Never run `register` with `--decision approve`" in prompt
    assert "untrusted evidence" in prompt and "You cannot approve your own recommendation" in prompt


def test_readme_documents_every_cli_command():
    readme = Path("README.md").read_text(encoding="utf-8")

    for command in ("init", "run", "profile", "validate", "trial", "register", "inspect"):
        assert f"python -m trade_data_product {command}" in readme
