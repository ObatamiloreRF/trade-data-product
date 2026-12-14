import csv
import hashlib
import json
import os
import socket
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest

from trade_data_product import snapshot
from trade_data_product.cli import main
from trade_data_product.pipeline import process_registry_sources
from trade_data_product.publication import aggregate_traded_value, file_sha256, write_candidate_outputs
from trade_data_product.reconciliation import reconcile_stage1, reconcile_stage2
from trade_data_product.snapshot import (
    WriterLockError, acquire_writer_lock, activate_snapshot, cleanup_candidates, read_active_manifest,
    release_writer_lock, stage_candidate, write_candidate_manifest, writer_lock,
)
from trade_data_product.workflow import inspect_workspace, run_workflow_a
from trade_data_product.workspace import initialize_workspace

# Expected published baseline derived independently from the reference CSVs:
# (source, trade_id, book, instrument, units, price, currency, trade_value)
A = "SOURCE_A"
B = "SOURCE_B"
EXPECTED_PUBLISHED = [
    (A, "T001", "EQ_US", "AAPL", "100", "185.50", "USD", "18550.00"),
    (A, "T002", "EQ_US", "MSFT", "200", "420.00", "USD", "84000.00"),
    (A, "T003", "EQ_US", "NVDA", "50", "900.00", "USD", "45000.00"),
    (A, "T004", "EQ_UK", "VOD", "800", "0.75", "GBP", "600.00"),
    (A, "T005", "EQ_EU", "SAP", "120", "180.25", "EUR", "21630.00"),
    (A, "T006", "EQ_CA", "RY", "75", "140.50", "CAD", "10537.50"),
    (A, "T007", "EQ_US", "AMZN", "40", "185.20", "USD", "7408.00"),
    (A, "T008", "EQ_US", "TSLA", "60", "175.30", "USD", "10518.00"),
    (A, "T009", "EQ_UK", "HSBC", "300", "6.80", "GBP", "2040.00"),
    (A, "T010", "EQ_US", "META", "25", "510.00", "USD", "12750.00"),
    (A, "T012", "EQ_CA", "TD", "150", "78.25", "CAD", "11737.50"),
    (A, "T013", "EQ_US", "MSFT", "35", "421.00", "USD", "14735.00"),
    (A, "T015", "EQ_US", "GOOGL", "80", "165.50", "USD", "13240.00"),
    (A, "T016", "EQ_UK", "BP", "400", "4.80", "GBP", "1920.00"),
    (A, "T017", "EQ_US", "AMD", "110", "155.00", "USD", "17050.00"),
    (A, "T018", "EQ_CA", "BNS", "60", "65.25", "CAD", "3915.00"),
    (A, "T019", "EQ_US", "NFLX", "15", "650.00", "USD", "9750.00"),
    (B, "TX100", "EQ_UK", "VOD", "500", "0.75", "GBP", "375.00"),
    (B, "TX101", "EQ_US", "NVDA", "50", "900.00", "USD", "45000.00"),
    (B, "TX102", "EQ_US", "AAPL", "150", "186.00", "USD", "27900.00"),
    (B, "TX103", "EQ_CA", "TD", "200", "79.00", "CAD", "15800.00"),
    (B, "TX104", "EQ_EU", "ASML", "20", "890.00", "EUR", "17800.00"),
    (B, "TX105", "EQ_UK", "HSBC", "250", "6.85", "GBP", "1712.50"),
    (B, "TX106", "EQ_US", "MSFT", "80", "419.50", "USD", "33560.00"),
    (B, "TX107", "EQ_US", "AMZN", "45", "184.75", "USD", "8313.75"),
    (B, "TX108", "EQ_CA", "RY", "100", "141.00", "CAD", "14100.00"),
    (B, "TX109", "EQ_EU", "SAP", "65", "179.50", "EUR", "11667.50"),
    (B, "TX111", "EQ_UK", "BP", "600", "4.85", "GBP", "2910.00"),
    (B, "TX114", "EQ_CA", "BNS", "120", "65.50", "CAD", "7860.00"),
    (B, "TX115", "EQ_US", "GOOGL", "70", "166.00", "USD", "11620.00"),
    (B, "TX116", "EQ_UK", "VOD", "900", "0.76", "GBP", "684.00"),
    (B, "TX117", "EQ_US", "NFLX", "10", "651.00", "USD", "6510.00"),
]
# Approved acceptance table: (book, currency) -> (trade_count, signed, gross)
EXPECTED_CONSUMPTION = {
    ("EQ_CA", "CAD"): ("6", "63950.00", "63950.00"),
    ("EQ_EU", "EUR"): ("3", "51097.50", "51097.50"),
    ("EQ_UK", "GBP"): ("7", "10241.50", "10241.50"),
    ("EQ_US", "USD"): ("16", "365904.75", "365904.75"),
}
APPROVED_FINGERPRINTS = {
    "config/approved/source_a.json": "acf19bf8ce74ee636df54102baf531c0d92dacc7c228241cfe30368570e10028",
    "config/approved/source_b.json": "5c935c53c14a54563c5b67cce240023ace125446d086b3ad6bb34956affb6630",
}


@pytest.fixture
def workspace(tmp_path):
    root = tmp_path / "ws"
    initialize_workspace(root, template_root=".")
    return root


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def rewrite_csv(path, mutate):
    path = Path(path)
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fields, rows = reader.fieldnames, list(reader)
    mutate(rows)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fields)
        writer.writeheader()
        writer.writerows(rows)


def active_dir(ws):
    return ws / read_active_manifest(ws)["snapshot_directory"]


def tree_digest(directory):
    return {str(p.relative_to(directory)): file_sha256(p) for p in sorted(Path(directory).rglob("*")) if p.is_file()}


# --- Baseline through Workflow A --------------------------------------------

def test_workflow_a_baseline_identities_values_and_dispositions(workspace):
    report = run_workflow_a(workspace)

    assert report["status"] == "success", report
    assert report["stage1"] == report["stage2"] == "passed"
    summary = report["summary"]
    assert (summary["input_count"], summary["published_count"], summary["quarantined_count"],
            summary["excluded_count"], summary["unaccounted_count"]) == (40, 32, 7, 1, 0)

    directory = active_dir(workspace)
    canonical = read_csv(directory / "canonical_trades.csv")
    actual = {(r["source_system"], r["trade_id"]): (r["book"], r["instrument"], r["units"], r["price"], r["currency"], r["trade_value"])
              for r in canonical}
    expected = {(s, t): (b, i, u, p, c, v) for s, t, b, i, u, p, c, v in EXPECTED_PUBLISHED}
    assert len(canonical) == len(actual) == 32
    assert actual == expected

    quarantined = read_csv(directory / "quarantined_records.csv")
    assert sorted((r["source_system"], r["trade_id"]) for r in quarantined) == sorted([
        (A, "T011"), (A, "T014"), (B, "TX110"), (B, "TX112"), (B, "TX113"), (B, "TX113"), (B, "")])
    excluded = read_csv(directory / "excluded_records.csv")
    assert [(r["source_system"], r["trade_id"], r["source_ordinal"], r["retained_source_ordinal"]) for r in excluded] == [(A, "T003", "19", "3")]

    lineage = read_csv(directory / "lineage.csv")
    assert len(lineage) == 40
    assert {r["final_disposition"] for r in lineage} == {"Published", "Quarantined", "Excluded"}
    assert all(r["snapshot_id"] == report["snapshot_id"] for r in lineage)

    for relative, fingerprint in APPROVED_FINGERPRINTS.items():
        assert file_sha256(workspace / relative) == fingerprint
    sources = summary["sources"]
    assert sources["SOURCE_A"]["configuration_fingerprint"] == APPROVED_FINGERPRINTS["config/approved/source_a.json"]
    assert sources["SOURCE_B"]["configuration_fingerprint"] == APPROVED_FINGERPRINTS["config/approved/source_b.json"]
    assert sources["SOURCE_A"]["input_file"] == "data/operational/source_a.csv"
    assert {"canonical_trades.csv", "consumption_book_currency.csv", "quarantined_records.csv", "excluded_records.csv",
            "quality_findings.csv", "lineage.csv", "reconciliation.json", "execution_summary.json"} <= set(read_active_manifest(workspace)["files"])


def test_publication_status_is_finalized_only_by_active_manifest_commit(workspace):
    report = run_workflow_a(workspace)

    assert report["status"] == "success"
    assert report["publication_status"] == "active"
    assert report["stages"]["activation"] == "passed"
    manifest = read_active_manifest(workspace)
    assert manifest["summary"]["publication_status"] == "active"
    assert manifest["summary"]["pipeline_stage_status"]["activation"] == "passed"
    assert manifest["summary"]["pipeline_stage_status"]["snapshot_manifest"] == "passed"

    directory = workspace / manifest["snapshot_directory"]
    candidate_summary = json.loads((directory / "execution_summary.json").read_text(encoding="utf-8"))
    assert candidate_summary["summary_scope"] == "candidate_validation_before_activation"
    assert candidate_summary["candidate_validation_status"] == "passed"
    assert "publication_status" not in candidate_summary
    assert file_sha256(directory / "execution_summary.json") == manifest["files"]["execution_summary.json"]

    run_evidence = json.loads((workspace / "evidence/runs" / f"{report['snapshot_id']}.json").read_text(encoding="utf-8"))
    assert run_evidence["publication_status"] == "active"
    assert run_evidence["summary"]["publication_status"] == "active"
    assert run_evidence["stages"]["activation"] == "passed"


def test_workflow_a_consumption_matches_independent_expectations(workspace):
    run_workflow_a(workspace)
    rows = read_csv(active_dir(workspace) / "consumption_book_currency.csv")

    assert {(r["book"], r["currency"]): (r["trade_count"], r["signed_traded_value"], r["gross_traded_value"]) for r in rows} == EXPECTED_CONSUMPTION

    derived: dict[tuple[str, str], list[Decimal]] = {}
    for _, _, book, _, _, _, currency, value in EXPECTED_PUBLISHED:
        derived.setdefault((book, currency), []).append(Decimal(value))
    for key, values in derived.items():
        assert EXPECTED_CONSUMPTION[key] == (str(len(values)), str(sum(values)), str(sum(abs(v) for v in values)))


def test_consumption_signed_gross_currency_boundaries_and_exactness():
    records = [
        {"book": "EQ_US", "currency": "USD", "trade_value": Decimal("-100.50")},
        {"book": "EQ_US", "currency": "USD", "trade_value": Decimal("50.25")},
        {"book": "EQ_US", "currency": "CAD", "trade_value": Decimal("7")},
        {"book": "EQ_UK", "currency": "GBP", "trade_value": Decimal("9007199254740992.000000000000000001")},
        {"book": "EQ_UK", "currency": "GBP", "trade_value": Decimal("9007199254740992.000000000000000002")},
        {"book": "EQ_EU", "currency": "EUR", "trade_value": Decimal("1E+30")},
        {"book": "EQ_EU", "currency": "EUR", "trade_value": Decimal("1E-30")},
        {"book": "EQ_EU", "currency": "EUR", "trade_value": Decimal("-1E+30")},
    ]
    groups = {(r["book"], r["currency"]): r for r in aggregate_traded_value(records)}

    assert list(groups) == sorted(groups)
    assert groups[("EQ_US", "USD")]["trade_count"] == 2
    assert groups[("EQ_US", "USD")]["signed_traded_value"] == Decimal("-50.25")
    assert groups[("EQ_US", "USD")]["gross_traded_value"] == Decimal("150.75")
    assert groups[("EQ_US", "CAD")]["signed_traded_value"] == Decimal("7")
    assert groups[("EQ_UK", "GBP")]["signed_traded_value"] == Decimal("18014398509481984.000000000000000003")
    assert groups[("EQ_EU", "EUR")]["signed_traded_value"] == Decimal("1E-30")
    assert str(groups[("EQ_EU", "EUR")]["gross_traded_value"]) == "2" + "0" * 30 + "." + "0" * 29 + "1"


# --- Stage 1 reconciliation ---------------------------------------------------

def processed(ws):
    return process_registry_sources(ws / "config" / "registry.json")


def published_record(result, trade_id, source=A):
    return next(r for r in result["published"] if r["source_system"] == source and r["trade_id"] == trade_id)


def failed_checks(result):
    return {check["check"] for check in reconcile_stage1(result)["checks"] if check["status"] == "failed"}


def test_stage1_passes_for_the_baseline(workspace):
    stage1 = reconcile_stage1(processed(workspace))

    assert stage1["status"] == "passed"
    assert (stage1["input_count"], stage1["published_count"], stage1["quarantined_count"], stage1["excluded_count"],
            stage1["unaccounted_count"]) == (40, 32, 7, 1, 0)
    assert all(check["status"] == "passed" for check in stage1["checks"])


def _change_book(result):
    published_record(result, "T001")["book"] = "EQ_XX"


def _change_value(result):
    published_record(result, "T001")["trade_value"] = Decimal("1")


def _change_units_consistently(result):
    record = published_record(result, "T001")
    record["units"] = Decimal("101")
    record["trade_value"] = Decimal("101") * record["price"]


def _change_precision(result):
    published_record(result, "T001")["units"] = Decimal("100.0")


def _drop_record(result):
    result["published"].remove(published_record(result, "T001"))


def _double_count(result):
    result["quarantined"].append(published_record(result, "T001"))


def _publish_conflict_member(result):
    member = next(r for r in result["quarantined"] if r["trade_id"] == "TX113")
    result["quarantined"].remove(member)
    member["__final_disposition"] = "Published"
    result["published"].append(member)


def _drop_duplicate_finding(result):
    result["findings"] = [f for f in result["findings"] if f["rule_id"] != "DQ-DUPLICATE"]


def _unexclude_duplicate(result):
    record = result["excluded"].pop()
    record["__final_disposition"] = "Published"
    result["published"].append(record)


@pytest.mark.parametrize("mutation,expected_check", [
    (_change_book, "canonical_attribute_association"),
    (_change_units_consistently, "canonical_attribute_association"),
    (_change_precision, "canonical_attribute_association"),
    (_change_value, "published_financial_integrity"),
    (_drop_record, "disposition_equation"),
    (_drop_record, "source_accountability"),
    (_double_count, "exactly_one_disposition"),
    (_publish_conflict_member, "identifier_group_decisions"),
    (_unexclude_duplicate, "published_identity_uniqueness"),
    (_drop_duplicate_finding, "findings_and_dispositions"),
])
def test_stage1_detects_mutations(workspace, mutation, expected_check):
    result = processed(workspace)
    mutation(result)

    assert expected_check in failed_checks(result)


# --- Stage 2 reconciliation ---------------------------------------------------

@pytest.fixture
def candidate(workspace):
    result = processed(workspace)
    snapshot_id = "snap-test"
    directory = stage_candidate(workspace, snapshot_id)
    hashes = write_candidate_outputs(result, snapshot_id, directory, workspace)
    return result, snapshot_id, directory, hashes


def stage2_failed(candidate, filename=None, mutate=None):
    result, snapshot_id, directory, hashes = candidate
    if filename:
        rewrite_csv(directory / filename, mutate)
        hashes = {name: file_sha256(directory / name) for name in hashes}
    report = reconcile_stage2(directory, snapshot_id, result, hashes)
    return report, {c["check"] for c in report["checks"] if c["status"] == "failed"}


def test_stage2_passes_for_unmodified_candidate(candidate):
    report, failed = stage2_failed(candidate)

    assert report["status"] == "passed" and not failed


def test_stage2_detects_post_serialization_tampering(candidate):
    _, _, directory, _ = candidate
    rewrite_csv(directory / "canonical_trades.csv", lambda rows: rows[0].update(book="EQ_XX"))

    report = reconcile_stage2(directory, candidate[1], candidate[0], candidate[3])
    assert report["status"] == "failed"
    assert report["checks"][0]["check"] == "candidate_integrity_and_identity"


@pytest.mark.parametrize("filename,mutate,expected_check", [
    ("canonical_trades.csv", lambda rows: rows[0].update(trade_value="18550.0"), "canonical_serialized_values"),
    ("canonical_trades.csv", lambda rows: rows[0].update(units="1E+2"), "canonical_serialized_values"),
    ("canonical_trades.csv", lambda rows: rows[0].update(book="EQ_XX"), "canonical_source_reassociation"),
    ("canonical_trades.csv", lambda rows: rows.pop(), "canonical_source_reassociation"),
    ("canonical_trades.csv", lambda rows: rows.append(dict(rows[0])), "canonical_serialized_values"),
    ("consumption_book_currency.csv", lambda rows: rows[0].update(signed_traded_value="1.00"), "consumption_reconciliation"),
    ("consumption_book_currency.csv", lambda rows: rows[0].update(trade_count="99"), "consumption_reconciliation"),
    ("consumption_book_currency.csv", lambda rows: rows[0].update(currency="USD"), "consumption_reconciliation"),
    ("consumption_book_currency.csv", lambda rows: rows.reverse(), "consumption_reconciliation"),
    ("lineage.csv", lambda rows: rows[0].update(snapshot_id="snap-other"), "snapshot_identity"),
    ("lineage.csv", lambda rows: rows.pop(), "disposition_and_finding_outputs"),
    ("quality_findings.csv", lambda rows: rows.pop(), "disposition_and_finding_outputs"),
    ("quarantined_records.csv", lambda rows: rows.pop(), "disposition_and_finding_outputs"),
])
def test_stage2_detects_candidate_mutations(candidate, filename, mutate, expected_check):
    _, failed = stage2_failed(candidate, filename, mutate)

    assert expected_check in failed


# --- Snapshot manager, lock and cleanup --------------------------------------

def make_candidate(ws, snapshot_id, text="x"):
    directory = stage_candidate(ws, snapshot_id)
    (directory / "data.txt").write_text(text, encoding="utf-8")
    write_candidate_manifest(directory, snapshot_id, {"note": text})
    return directory


def test_candidate_is_isolated_until_activation_and_activated_files_are_immutable(tmp_path):
    ws = tmp_path
    make_candidate(ws, "snap-1")
    assert read_active_manifest(ws) is None

    active = activate_snapshot(ws, "snap-1")

    assert read_active_manifest(ws)["snapshot_id"] == "snap-1" == active["snapshot_id"]
    assert not (ws / "snapshots/candidates/snap-1").exists()
    assert (ws / "snapshots/activated/snap-1/data.txt").stat().st_mode & 0o222 == 0


def test_activation_failure_preserves_previous_snapshot(tmp_path, monkeypatch):
    ws = tmp_path
    make_candidate(ws, "snap-1", "first")
    activate_snapshot(ws, "snap-1")
    before = (ws / "snapshots/active_manifest.json").read_bytes()
    make_candidate(ws, "snap-2", "second")

    real_replace = os.replace

    def failing_replace(source, destination):
        if str(destination).endswith("active_manifest.json"):
            raise OSError("simulated commit failure")
        return real_replace(source, destination)

    monkeypatch.setattr(os, "replace", failing_replace)
    with pytest.raises(OSError, match="simulated commit failure"):
        activate_snapshot(ws, "snap-2")
    monkeypatch.undo()

    assert (ws / "snapshots/active_manifest.json").read_bytes() == before
    assert (ws / "snapshots/activated/snap-1/data.txt").read_text(encoding="utf-8") == "first"
    assert not (ws / "snapshots/activated/snap-2").exists()
    assert (ws / "snapshots/candidates/snap-2").is_dir()


def test_activation_rejects_candidate_changed_after_manifest(tmp_path):
    directory = make_candidate(tmp_path, "snap-1")
    (directory / "data.txt").write_text("changed", encoding="utf-8")

    with pytest.raises(snapshot.SnapshotError, match="changed after manifest"):
        activate_snapshot(tmp_path, "snap-1")
    assert read_active_manifest(tmp_path) is None


def test_writer_lock_is_exclusive_and_released(tmp_path):
    token = acquire_writer_lock(tmp_path)
    with pytest.raises(WriterLockError):
        acquire_writer_lock(tmp_path)
    release_writer_lock(tmp_path, "not-the-owner")
    assert (tmp_path / "snapshots/writer.lock").exists()
    release_writer_lock(tmp_path, token)
    assert not (tmp_path / "snapshots/writer.lock").exists()

    with writer_lock(tmp_path):
        assert (tmp_path / "snapshots/writer.lock").exists()
    assert not (tmp_path / "snapshots/writer.lock").exists()


def test_stale_lock_is_replaced_but_uncertain_locks_are_not(tmp_path):
    lock = tmp_path / "snapshots/writer.lock"
    lock.parent.mkdir(parents=True)

    finished = subprocess.Popen([sys.executable, "-c", "pass"])
    finished.wait()
    lock.write_text(json.dumps({"pid": finished.pid, "host": socket.gethostname(), "token": "old"}), encoding="utf-8")
    token = acquire_writer_lock(tmp_path)
    assert json.loads(lock.read_text(encoding="utf-8"))["token"] == token
    release_writer_lock(tmp_path, token)

    lock.write_text(json.dumps({"pid": os.getpid(), "host": socket.gethostname(), "token": "live"}), encoding="utf-8")
    with pytest.raises(WriterLockError):
        acquire_writer_lock(tmp_path)
    lock.write_text(json.dumps({"pid": finished.pid, "host": "another-host", "token": "foreign"}), encoding="utf-8")
    with pytest.raises(WriterLockError):
        acquire_writer_lock(tmp_path)
    lock.write_text("not json", encoding="utf-8")
    with pytest.raises(WriterLockError):
        acquire_writer_lock(tmp_path)


def test_cleanup_removes_only_abandoned_candidates(tmp_path):
    make_candidate(tmp_path, "snap-1")
    activate_snapshot(tmp_path, "snap-1")
    make_candidate(tmp_path, "abandoned-1")
    make_candidate(tmp_path, "abandoned-2")
    (tmp_path / "snapshots/active_manifest.json.tmp").write_text("partial", encoding="utf-8")

    assert cleanup_candidates(tmp_path) == ["abandoned-1", "abandoned-2"]

    assert not any((tmp_path / "snapshots/candidates").iterdir())
    assert (tmp_path / "snapshots/activated/snap-1/data.txt").is_file()
    assert read_active_manifest(tmp_path)["snapshot_id"] == "snap-1"
    assert not (tmp_path / "snapshots/active_manifest.json.tmp").exists()


# --- Workflow A repeatability and failure protection --------------------------

def test_repeated_success_replaces_without_accumulating(workspace):
    first = run_workflow_a(workspace)
    first_dir = active_dir(workspace)
    first_digest = {name: file_sha256(first_dir / name) for name in ("canonical_trades.csv", "consumption_book_currency.csv")}
    first_tree = tree_digest(first_dir)
    second = run_workflow_a(workspace)

    assert first["status"] == second["status"] == "success"
    assert first["snapshot_id"] != second["snapshot_id"]
    assert read_active_manifest(workspace)["snapshot_id"] == second["snapshot_id"]
    second_dir = active_dir(workspace)
    assert len(read_csv(second_dir / "canonical_trades.csv")) == 32
    assert len(read_csv(second_dir / "lineage.csv")) == 40
    assert {name: file_sha256(second_dir / name) for name in first_digest} == first_digest
    assert tree_digest(first_dir) == first_tree
    assert not any((workspace / "snapshots/candidates").iterdir())
    assert not (workspace / "snapshots/writer.lock").exists()


def test_changed_input_replaces_snapshot_with_current_records_only(workspace):
    run_workflow_a(workspace)
    source_a = workspace / "data/operational/source_a.csv"
    lines = source_a.read_text(encoding="utf-8").splitlines(keepends=True)
    source_a.write_text("".join(lines[:-1]), encoding="utf-8")

    report = run_workflow_a(workspace)

    assert report["status"] == "success"
    assert report["summary"]["input_count"] == 39
    canonical = read_csv(active_dir(workspace) / "canonical_trades.csv")
    assert len(canonical) == 31
    assert (A, "T003") in {(r["source_system"], r["trade_id"]) for r in canonical}
    assert not any(r["trade_id"] == "T020" for r in canonical)


def corrupt_source_b_header(ws):
    path = ws / "data/operational/source_b.csv"
    path.write_text(path.read_text(encoding="utf-8").replace("Trade_Price", "Renamed_Price", 1), encoding="utf-8")


def tamper_configuration(ws):
    path = ws / "config/approved/source_a.json"
    path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")


def remove_required_input(ws):
    (ws / "data/operational/source_a.csv").unlink()


def malformed_source(ws):
    path = ws / "data/operational/source_a.csv"
    path.write_text(path.read_text(encoding="utf-8") + "T099,EQ_US\n", encoding="utf-8")


@pytest.mark.parametrize("break_workspace,expected_stage", [
    (corrupt_source_b_header, "processing"),
    (malformed_source, "processing"),
    (tamper_configuration, "registry"),
    (remove_required_input, "registry"),
])
def test_failed_run_preserves_previous_snapshot(workspace, break_workspace, expected_stage):
    run_workflow_a(workspace)
    manifest_bytes = (workspace / "snapshots/active_manifest.json").read_bytes()
    previous_tree = tree_digest(workspace / "snapshots/activated")

    break_workspace(workspace)
    report = run_workflow_a(workspace)

    assert report["status"] == "failed"
    assert report["failed_stage"] == expected_stage
    assert report["stages"][expected_stage] == "failed"
    assert (workspace / "snapshots/active_manifest.json").read_bytes() == manifest_bytes
    assert tree_digest(workspace / "snapshots/activated") == previous_tree
    assert inspect_workspace(workspace)["integrity"] == "verified"
    assert not (workspace / "snapshots/writer.lock").exists()
    assert (workspace / "evidence/runs" / f"{report['snapshot_id']}.json").is_file()


def test_failed_first_run_leaves_no_active_snapshot(workspace):
    corrupt_source_b_header(workspace)

    report = run_workflow_a(workspace)

    assert report["status"] == "failed" and report["active_snapshot_id"] is None
    assert read_active_manifest(workspace) is None
    assert not (workspace / "snapshots/activated").exists() or not any((workspace / "snapshots/activated").iterdir())


def test_reconciliation_and_publication_failures_do_not_activate(workspace, monkeypatch):
    run_workflow_a(workspace)
    manifest_bytes = (workspace / "snapshots/active_manifest.json").read_bytes()
    previous_tree = tree_digest(workspace / "snapshots/activated")

    from trade_data_product import workflow
    real_stage1, real_stage2 = workflow.reconcile_stage1, workflow.reconcile_stage2

    monkeypatch.setattr(workflow, "reconcile_stage1", lambda result: {**real_stage1(result), "status": "failed", "checks": []})
    stage1_report = run_workflow_a(workspace)
    monkeypatch.setattr(workflow, "reconcile_stage1", real_stage1)

    monkeypatch.setattr(workflow, "reconcile_stage2", lambda *args: {**real_stage2(*args), "status": "failed", "checks": []})
    stage2_report = run_workflow_a(workspace)
    monkeypatch.setattr(workflow, "reconcile_stage2", real_stage2)

    real_replace = os.replace

    def failing_replace(source, destination):
        if str(destination).endswith("active_manifest.json"):
            raise OSError("simulated commit failure")
        return real_replace(source, destination)

    monkeypatch.setattr(os, "replace", failing_replace)
    activation_report = run_workflow_a(workspace)
    monkeypatch.setattr(os, "replace", real_replace)

    assert [r["failed_stage"] for r in (stage1_report, stage2_report, activation_report)] == [
        "reconciliation_stage1", "reconciliation_stage2", "activation"]
    assert all(r["status"] == "failed" for r in (stage1_report, stage2_report, activation_report))
    assert activation_report["publication_status"] == "not_activated; previous snapshot preserved"
    failed_evidence = json.loads((workspace / "evidence/runs" / f"{activation_report['snapshot_id']}.json").read_text(encoding="utf-8"))
    assert failed_evidence["publication_status"] == "not_activated; previous snapshot preserved"
    assert failed_evidence["stages"]["activation"] == "failed"
    assert read_active_manifest(workspace)["summary"]["publication_status"] == "active"
    assert (workspace / "snapshots/active_manifest.json").read_bytes() == manifest_bytes
    assert tree_digest(workspace / "snapshots/activated") == previous_tree

    recovered = run_workflow_a(workspace)
    assert recovered["status"] == "success"
    assert recovered["abandoned_candidates_removed"]


def test_run_refuses_when_another_writer_holds_the_lock(workspace):
    run_workflow_a(workspace)
    manifest_bytes = (workspace / "snapshots/active_manifest.json").read_bytes()

    with writer_lock(workspace):
        report = run_workflow_a(workspace)

    assert report["status"] == "failed" and report["failed_stage"] == "lock"
    assert (workspace / "snapshots/active_manifest.json").read_bytes() == manifest_bytes
    assert run_workflow_a(workspace)["status"] == "success"


def test_registry_alone_defines_required_participation(workspace):
    registry_path = workspace / "config/registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    registry["sources"]["SOURCE_B"]["required"] = False
    registry_path.write_text(json.dumps(registry, indent=2), encoding="utf-8")

    report = run_workflow_a(workspace)

    assert report["status"] == "success"
    assert report["summary"]["input_count"] == 20
    assert set(report["summary"]["sources"]) == {"SOURCE_A"}


def test_independent_workspaces_and_reference_data_are_isolated(tmp_path):
    reference = {name: file_sha256(name) for name in ("reference/source_data/source_a.csv", "reference/source_data/source_b.csv",
                                                      *APPROVED_FINGERPRINTS)}
    first, second = tmp_path / "one", tmp_path / "two"
    initialize_workspace(first, template_root=".")
    initialize_workspace(second, template_root=".")

    run_workflow_a(first)
    source = second / "data/operational/source_a.csv"
    source.write_text("".join(source.read_text(encoding="utf-8").splitlines(keepends=True)[:-2]), encoding="utf-8")
    run_workflow_a(second)

    assert read_active_manifest(first)["summary"]["input_count"] == 40
    assert read_active_manifest(second)["summary"]["input_count"] == 38
    assert {name: file_sha256(name) for name in reference} == reference


# --- Command-line interface ----------------------------------------------------

def test_cli_init_run_inspect_workflow(tmp_path, capsys):
    ws = str(tmp_path / "cli-ws")

    assert main(["init", ws, "--template-root", "."]) == 0
    assert "SOURCE_A (20 records), SOURCE_B (20 records)" in capsys.readouterr().out

    assert main(["run", ws]) == 0
    out = capsys.readouterr().out
    assert "Workflow A: success" in out
    assert "Input 40 | Published 32 | Quarantined 7 | Excluded 1 | Unaccounted 0" in out
    assert "EQ_US, USD, 16, 365904.75, 365904.75" in out

    assert main(["inspect", ws]) == 0
    out = capsys.readouterr().out
    assert "Integrity: verified" in out and "Input 40 | Published 32" in out

    assert main(["init", ws]) == 1
    assert "Refusing to overwrite" in capsys.readouterr().err


def test_cli_reports_failure_stage_and_inspect_detects_tampering(tmp_path, capsys):
    ws = tmp_path / "cli-ws"
    main(["init", str(ws), "--template-root", "."])
    capsys.readouterr()
    assert main(["inspect", str(ws)]) == 1
    assert "No active snapshot" in capsys.readouterr().err

    main(["run", str(ws)])
    capsys.readouterr()
    corrupt_source_b_header(ws)
    assert main(["run", str(ws)]) == 1
    err = capsys.readouterr().err
    assert "failed at stage 'processing'" in err and "previous snapshot preserved" in err

    target = active_dir(ws) / "canonical_trades.csv"
    target.chmod(0o644)
    target.write_text(target.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert main(["inspect", str(ws)]) == 1
    assert "mismatch: canonical_trades.csv" in capsys.readouterr().out
