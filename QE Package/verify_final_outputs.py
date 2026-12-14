"""Independent, standard-library-only verification of the preserved QE outputs.

This script intentionally does not import trade_data_product or its processing code.
Run from any directory with the repository's configured Python interpreter.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation, getcontext
from pathlib import Path

getcontext().prec = 50
ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "QE Package" / "evidence"
ONBOARDING = EVIDENCE / "onboarding" / "source_c"
TRIAL = ONBOARDING / "trial_outputs"
BASELINE = EVIDENCE / "baseline_ab_corrected" / "snapshot"
FINAL = EVIDENCE / "workflow_a_final" / "snapshot"
SOURCES = {
    "SOURCE_A": {
        "path": ROOT / "reference" / "source_data" / "source_a.csv",
        "file": "data/operational/source_a.csv",
        "columns": ("Trade_ID", "Book", "Instrument", "Quantity", "Price", "Currency"),
    },
    "SOURCE_B": {
        "path": ROOT / "reference" / "source_data" / "source_b.csv",
        "file": "data/operational/source_b.csv",
        "columns": ("Transaction_Ref", "Portfolio", "Security", "Units", "Trade_Price", "CCY"),
    },
    "SOURCE_C": {
        "path": ONBOARDING / "source_c_original.csv",
        "file": "data/operational/SOURCE_C.csv",
        "columns": ("Deal_Reference", "Trading_Desk", "Asset_Code", "Executed_Units", "Execution_Rate", "Settlement_Currency"),
    },
}
SUPPORTED_CURRENCIES = {"USD", "CAD", "GBP", "EUR"}
TEXT_FIELDS = ("trade_id", "source_system", "book", "instrument", "currency")
DECIMAL_FIELDS = ("units", "price", "trade_value")
checks: dict[str, dict[str, object]] = {}
failures: list[str] = []


def check(name: str, ok: bool, detail: object = None) -> None:
    checks[name] = {"status": "passed" if ok else "failed", "detail": detail}
    if not ok:
        failures.append(name)


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    return rows, fields


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def to_decimal(text: str | None) -> Decimal | None:
    if text is None or not text.strip():
        return None
    try:
        value = Decimal(text.strip())
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def load_expected() -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    for source, spec in SOURCES.items():
        path = Path(spec["path"])
        with path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            _ = reader.fieldnames
            previous_line = reader.line_num
            for ordinal, raw in enumerate(reader, 1):
                start_line = previous_line + 1
                end_line = reader.line_num
                previous_line = end_line
                trade_col, book_col, instrument_col, units_col, price_col, currency_col = spec["columns"]
                trade_id = (raw.get(trade_col) or "").strip()
                book = (raw.get(book_col) or "").strip()
                instrument = (raw.get(instrument_col) or "").strip()
                units = to_decimal(raw.get(units_col))
                price = to_decimal(raw.get(price_col))
                currency = (raw.get(currency_col) or "").strip().upper()
                value = units * price if units is not None and price is not None else None
                canonical = {
                    "trade_id": trade_id,
                    "source_system": source,
                    "book": book,
                    "instrument": instrument,
                    "units": units,
                    "price": price,
                    "currency": currency,
                    "trade_value": value,
                }
                invalid_fields = []
                for field in ("trade_id", "book", "instrument", "currency"):
                    if not canonical[field]:
                        invalid_fields.append(("DQ-COMPLETE", field))
                if units is None:
                    invalid_fields.append(("DQ-NUMERIC", "units"))
                elif units == 0:
                    invalid_fields.append(("DQ-BOUNDARY", "units"))
                if price is None:
                    invalid_fields.append(("DQ-NUMERIC", "price"))
                elif price <= 0:
                    invalid_fields.append(("DQ-BOUNDARY", "price"))
                if currency and currency not in SUPPORTED_CURRENCIES:
                    invalid_fields.append(("DQ-CURRENCY", "currency"))
                records.append({
                    "source": source,
                    "ordinal": ordinal,
                    "start_line": start_line,
                    "end_line": end_line,
                    "raw": raw,
                    "source_file": spec["file"],
                    "canonical": canonical,
                    "invalid_fields": invalid_fields,
                    "valid": not invalid_fields,
                    "status": "Quarantined" if invalid_fields else "Published",
                    "retained_source_ordinal": "",
                })

    groups: dict[tuple[str, str], list[dict[str, object]]] = defaultdict(list)
    for record in records:
        canonical = record["canonical"]
        if canonical["trade_id"]:
            groups[(record["source"], canonical["trade_id"])].append(record)
    for group in groups.values():
        if len(group) < 2:
            continue
        payloads = [tuple(record["canonical"][field] for field in ("trade_id", "book", "instrument", "units", "price", "currency")) for record in group]
        if all(record["valid"] for record in group) and all(payload == payloads[0] for payload in payloads):
            representative = min(group, key=lambda record: record["ordinal"])
            for record in group:
                if record is representative:
                    record["status"] = "Published"
                else:
                    record["status"] = "Excluded"
                    record["retained_source_ordinal"] = representative["ordinal"]
        else:
            for record in group:
                record["status"] = "Quarantined"
                record["invalid_fields"].append(("DQ-CONFLICT", "trade_id"))
    return records


def canonical_map(rows: list[dict[str, str]]) -> tuple[dict[tuple[str, str], dict[str, str]], list[str]]:
    result: dict[tuple[str, str], dict[str, str]] = {}
    duplicates: list[str] = []
    for row in rows:
        key = (row["source_system"], row["trade_id"])
        if key in result:
            duplicates.append(f"duplicate canonical key {key}")
        result[key] = row
    return result, duplicates


def compare_canonical(path: Path, expected: list[dict[str, object]], label: str) -> list[str]:
    actual_rows, fields = read_csv(path)
    expected_rows = [record["canonical"] for record in expected if record["status"] == "Published"]
    expected_keys = {(row["source_system"], row["trade_id"]) for row in expected_rows}
    actual, duplicate_keys = canonical_map(actual_rows)
    errors = list(duplicate_keys)
    if set(actual) != expected_keys:
        errors.append(f"identity keys differ; missing={sorted(expected_keys - set(actual))}; extra={sorted(set(actual) - expected_keys)}")
    required_fields = ["trade_id", "source_system", "book", "instrument", "units", "price", "currency", "trade_value"]
    if fields != required_fields:
        errors.append(f"schema differs: {fields}")
    for wanted in expected_rows:
        key = (wanted["source_system"], wanted["trade_id"])
        got = actual.get(key)
        if got is None:
            continue
        for field in TEXT_FIELDS:
            if got.get(field) != wanted[field]:
                errors.append(f"{label} {key} {field}: expected {wanted[field]!r}, got {got.get(field)!r}")
        for field in DECIMAL_FIELDS:
            parsed = to_decimal(got.get(field))
            if parsed != wanted[field]:
                errors.append(f"{label} {key} {field}: expected {wanted[field]}, got {got.get(field)!r}")
    check(f"{label}_canonical_exact", not errors, {"expected_count": len(expected_rows), "actual_count": len(actual_rows), "mismatches": errors[:12]})
    return errors


def expected_consumption(records: list[dict[str, object]], source_filter: set[str] | None = None) -> dict[tuple[str, str], dict[str, object]]:
    aggregates: dict[tuple[str, str], dict[str, object]] = {}
    for record in records:
        if record["status"] != "Published" or (source_filter is not None and record["source"] not in source_filter):
            continue
        row = record["canonical"]
        key = (row["book"], row["currency"])
        agg = aggregates.setdefault(key, {"trade_count": 0, "signed": Decimal(0), "gross": Decimal(0)})
        trade_value = row["trade_value"]
        agg["trade_count"] += 1
        agg["signed"] += trade_value
        agg["gross"] += abs(trade_value)
    return aggregates


def compare_consumption(path: Path, expected: dict[tuple[str, str], dict[str, object]], label: str) -> None:
    rows, _ = read_csv(path)
    actual = {(row["book"], row["currency"]): row for row in rows}
    errors = []
    if set(actual) != set(expected):
        errors.append(f"groups differ: expected={sorted(expected)} actual={sorted(actual)}")
    for key, wanted in expected.items():
        got = actual.get(key)
        if got is None:
            continue
        if int(got["trade_count"]) != wanted["trade_count"]:
            errors.append(f"{key} trade_count expected {wanted['trade_count']} got {got['trade_count']}")
        for field, value in (("signed_traded_value", wanted["signed"]), ("gross_traded_value", wanted["gross"])):
            if to_decimal(got[field]) != value:
                errors.append(f"{key} {field} expected {value} got {got[field]}")
    check(f"{label}_consumption_exact", not errors, {"expected_groups": len(expected), "actual_groups": len(actual), "mismatches": errors})


def verify_snapshot_hashes(snapshot_dir: Path, manifest_path: Path, label: str) -> None:
    manifest = read_json(manifest_path)
    errors = []
    if not manifest.get("snapshot_id"):
        errors.append("manifest snapshot_id is missing")
    for name, expected_hash in manifest.get("files", {}).items():
        file_path = snapshot_dir / name
        if not file_path.is_file():
            errors.append(f"missing manifest file: {name}")
            continue
        if sha256(file_path) != expected_hash:
            errors.append(f"hash mismatch: {name}")
    check(f"{label}_manifest_hashes", not errors, {"file_count": len(manifest.get("files", {})), "mismatches": errors})


expected = load_expected()
expected_by_key = {(record["source"], record["ordinal"]): record for record in expected}
expected_counts = Counter(record["status"] for record in expected)
counts_by_source = {
    source: dict(Counter(record["status"] for record in expected if record["source"] == source))
    for source in SOURCES
}
check("independent_expected_record_totals", len(expected) == 60 and expected_counts == Counter({"Published": 41, "Quarantined": 17, "Excluded": 2}), {
    "input": len(expected), "published": expected_counts["Published"], "quarantined": expected_counts["Quarantined"], "excluded": expected_counts["Excluded"], "by_source": counts_by_source,
})

# Full A/B/C canonical output, disposition outputs and row-level original lineage.
lineage_rows, _ = read_csv(FINAL / "lineage.csv")
lineage = {(row["source_system"], int(row["source_ordinal"])): row for row in lineage_rows}
lineage_errors = []
if set(lineage) != set(expected_by_key):
    lineage_errors.append(f"lineage key set differs: expected={len(expected_by_key)} actual={len(lineage)}")
for key, wanted in expected_by_key.items():
    got = lineage.get(key)
    if got is None:
        continue
    if got["final_disposition"] != wanted["status"]:
        lineage_errors.append(f"{key} disposition expected {wanted['status']} got {got['final_disposition']}")
    if got["source_file"] != wanted["source_file"]:
        lineage_errors.append(f"{key} source_file expected {wanted['source_file']} got {got['source_file']}")
    if int(got["source_physical_start_line"]) != wanted["start_line"] or int(got["source_physical_line"]) != wanted["end_line"]:
        lineage_errors.append(f"{key} physical line positions differ")
    if got["trade_id"] != wanted["canonical"]["trade_id"]:
        lineage_errors.append(f"{key} normalized identifier differs")
    original = json.loads(got["original_source_values"])
    if original != wanted["raw"]:
        lineage_errors.append(f"{key} original source values differ")
check("complete_original_lineage_and_dispositions", not lineage_errors, {"lineage_rows": len(lineage_rows), "mismatches": lineage_errors[:12]})

for filename, status, label in (("quarantined_records.csv", "Quarantined", "quarantined"), ("excluded_records.csv", "Excluded", "excluded")):
    actual_rows, _ = read_csv(FINAL / filename)
    actual_keys = {(row["source_system"], int(row["source_ordinal"])) for row in actual_rows}
    expected_keys = {key for key, record in expected_by_key.items() if record["status"] == status}
    check(f"{label}_identity_set", actual_keys == expected_keys, {
        "expected": sorted((source, ordinal, expected_by_key[(source, ordinal)]["canonical"]["trade_id"]) for source, ordinal in expected_keys),
        "actual_count": len(actual_keys),
    })

compare_canonical(FINAL / "canonical_trades.csv", expected, "final_abc")
compare_consumption(FINAL / "consumption_book_currency.csv", expected_consumption(expected), "final_abc")

# A/B regression against both the approved acceptance baseline and the corrected pre-C snapshot.
ab_expected = [record for record in expected if record["source"] in {"SOURCE_A", "SOURCE_B"}]
compare_canonical(BASELINE / "canonical_trades.csv", ab_expected, "corrected_ab_baseline")
compare_consumption(BASELINE / "consumption_book_currency.csv", expected_consumption(expected, {"SOURCE_A", "SOURCE_B"}), "corrected_ab_baseline")
final_rows, _ = read_csv(FINAL / "canonical_trades.csv")
final_ab_rows = [row for row in final_rows if row["source_system"] in {"SOURCE_A", "SOURCE_B"}]
baseline_rows, _ = read_csv(BASELINE / "canonical_trades.csv")
def stable_canonical(rows: list[dict[str, str]]) -> dict[tuple[str, str], tuple[str, ...]]:
    fields = ("trade_id", "source_system", "book", "instrument", "units", "price", "currency", "trade_value")
    return {(row["source_system"], row["trade_id"]): tuple(row[field] for field in fields) for row in rows}
check("ab_canonical_regression", stable_canonical(final_ab_rows) == stable_canonical(baseline_rows), {
    "baseline_rows": len(baseline_rows), "final_ab_rows": len(final_ab_rows),
})

# Independently verify quality finding rule counts and exact decimal/currency cases.
expected_rules: Counter[str] = Counter()
for record in expected:
    expected_rules.update(rule for rule, _field in record["invalid_fields"])
    if record["status"] == "Excluded":
        expected_rules["DQ-DUPLICATE"] += 1
actual_findings, _ = read_csv(FINAL / "quality_findings.csv")
actual_rules = Counter(row["rule_id"] for row in actual_findings)
check("quality_rule_counts", actual_rules == expected_rules, {"expected": dict(sorted(expected_rules.items())), "actual": dict(sorted(actual_rules.items()))})

source_c_published = [record for record in expected if record["source"] == "SOURCE_C" and record["status"] == "Published"]
c_units = [record["canonical"]["units"] for record in source_c_published]
c_prices = [record["canonical"]["price"] for record in source_c_published]
high_precision = {Decimal("1.00000000000000001"), Decimal("1.00000000000000002")}
check("signed_and_fractional_source_c_units", any(value < 0 for value in c_units) and any(value % 1 != 0 for value in c_units), {"negative_published_units": sum(value < 0 for value in c_units), "fractional_published_units": sum(value % 1 != 0 for value in c_units)})
check("high_precision_source_c_prices", high_precision.issubset(set(c_prices)), {"verified_prices": sorted(map(str, high_precision))})
actual_canonical_rows, _ = read_csv(FINAL / "canonical_trades.csv")
check("currency_safe_consumption", all(row["currency"] in SUPPORTED_CURRENCIES for row in read_csv(FINAL / "consumption_book_currency.csv")[0]), {"currencies": sorted({row["currency"] for row in read_csv(FINAL / "consumption_book_currency.csv")[0]})})
check("venue_preserved_in_all_source_c_lineage", all("Venue" in json.loads(lineage[("SOURCE_C", ordinal)]["original_source_values"]) for ordinal in range(1, 21)), {"source_c_lineage_rows": sum(key[0] == "SOURCE_C" for key in lineage)})

# Stage reconciliation, publication boundary, approval binding and snapshot integrity.
reconciliation = read_json(FINAL / "reconciliation.json")
check("both_reconciliation_stages", reconciliation["stage1"]["status"] == "passed" and reconciliation["stage2"]["status"] == "passed" and all(c["status"] == "passed" and c["failure_count"] == 0 for stage in (reconciliation["stage1"], reconciliation["stage2"]) for c in stage["checks"]), {"stage1": reconciliation["stage1"]["status"], "stage2": reconciliation["stage2"]["status"], "checks": sum(len(stage["checks"]) for stage in (reconciliation["stage1"], reconciliation["stage2"]))})
active_manifest_path = EVIDENCE / "workflow_a_final" / "active_manifest.json"
active_manifest = read_json(active_manifest_path)
run = read_json(EVIDENCE / "workflow_a_final" / "run.json")
summary = read_json(FINAL / "execution_summary.json")
check("active_snapshot_and_run_status", active_manifest["snapshot_id"] == run["active_snapshot_id"] == run["snapshot_id"] and run["status"] == "success" and run["publication_status"] == "active" and run["stages"]["activation"] == "passed" and active_manifest["snapshot_directory"].endswith(run["snapshot_id"]), {"snapshot_id": run["snapshot_id"], "run_status": run["status"], "publication_status": run["publication_status"]})
check("qe_d001_fixed_summary_semantics", "publication_status" not in summary and "activation" not in summary["pipeline_stage_status"] and summary["summary_scope"] == "candidate_validation_before_activation", {"summary_scope": summary.get("summary_scope"), "status_in_snapshot_summary": summary.get("publication_status"), "active_status_in_post_commit_run": run.get("publication_status")})
verify_snapshot_hashes(FINAL, active_manifest_path, "final_abc")
verify_snapshot_hashes(BASELINE, BASELINE / "snapshot_manifest.json", "corrected_ab_baseline")
check("active_snapshot_read_only", all((FINAL / name).stat().st_mode & 0o222 == 0 for name in read_json(FINAL / "snapshot_manifest.json")["files"]), {"read_only": all((FINAL / name).stat().st_mode & 0o222 == 0 for name in read_json(FINAL / "snapshot_manifest.json")["files"])})

# Confirm historical defect evidence and failure protection remain accurately scoped.
pre_fix = read_json(EVIDENCE / "qe_d001" / "pre_fix_snapshot" / "execution_summary.json")
pre_fix_run = read_json(EVIDENCE / "qe_d001" / "pre_fix_run.json")
failed_run = read_json(EVIDENCE / "qe_d001" / "failure_run" / "run.json")
corrected_baseline_run = read_json(EVIDENCE / "baseline_ab_corrected" / "run.json")
check("qe_d001_pre_fix_defect_evidence", pre_fix.get("publication_status") == "validated_for_activation" and "activation" not in pre_fix.get("pipeline_stage_status", {}) and pre_fix_run.get("status") == "success" and pre_fix_run.get("stages", {}).get("activation") == "passed" and pre_fix_run.get("active_snapshot_id") == pre_fix_run.get("snapshot_id"), {"pre_fix_summary_publication_status": pre_fix.get("publication_status"), "pre_fix_run_status": pre_fix_run.get("status"), "activation_stage": pre_fix_run.get("stages", {}).get("activation")})
check("qe_d001_failed_activation_protection", failed_run.get("status") == "failed" and failed_run.get("failed_stage") == "activation" and failed_run.get("active_snapshot_id") == failed_run.get("previous_active_snapshot_id") == corrected_baseline_run.get("snapshot_id") and failed_run.get("publication_status") == "not_activated; previous snapshot preserved", {"failed_stage": failed_run.get("failed_stage"), "preserved_snapshot": failed_run.get("active_snapshot_id")})

# Source C onboarding: approvals bind the exact data, recommendation and config bytes.
profile = read_json(ONBOARDING / "profile.json")
validation = read_json(ONBOARDING / "validation.json")
trial = read_json(ONBOARDING / "trial.json")
approval = read_json(ONBOARDING / "approval.json")
decision = read_json(ONBOARDING / "decision.json")["decisions"][0]
recommendation_path = ONBOARDING / "recommendation.json"
proposed_path = ONBOARDING / "proposed_configuration.json"
approved_path = ONBOARDING / "approved_configuration.json"
source_original = ONBOARDING / "source_c_original.csv"
source_operational = ONBOARDING / "source_c_operational.csv"
config_hash = sha256(approved_path)
source_hash = sha256(source_original)
recommendation_hash = sha256(recommendation_path)
check("source_c_human_approval_and_registration", approval.get("approval_status") == "approved" and approval.get("human_decision", {}).get("reviewed_by") == "Tami" and decision.get("decision") == "approved" and decision.get("outcome") == "registered" and approval.get("configuration_fingerprint") == config_hash == validation.get("configuration_fingerprint") == trial.get("configuration_fingerprint"), {"reviewer": approval.get("human_decision", {}).get("reviewed_by"), "approved_utc": approval.get("human_decision", {}).get("decided_utc"), "configuration_fingerprint": config_hash})
run_sources = run["summary"]["sources"]
check("source_c_data_and_evidence_binding", source_hash == sha256(source_operational) == profile.get("input_sha256") == validation.get("input_sha256") == trial.get("input_sha256") == run_sources["SOURCE_C"]["input_sha256"], {
    "source_sha256": source_hash,
    "profile_validation_trial_and_run_hashes_match": True,
})
check("source_c_proposal_and_approval_evidence_binding", proposed_path.read_bytes() == approved_path.read_bytes() and recommendation_hash == approval["proposal_reference"]["recommendation_sha256"] == validation.get("recommendation_sha256") == trial.get("recommendation_sha256") and approval.get("human_decision", {}).get("clarifications") == decision.get("clarifications"), {
    "recommendation_sha256": recommendation_hash,
    "approved_and_proposed_bytes_identical": proposed_path.read_bytes() == approved_path.read_bytes(),
    "clarification_count": len(approval.get("human_decision", {}).get("clarifications", [])),
})
check("source_c_validation_and_trial_passed", validation.get("status") == "passed" and trial.get("status") == "passed" and trial.get("stage1") == "passed" and trial.get("stage2") == "passed" and trial.get("input_count") == 20 and trial.get("published_count") == 9 and trial.get("quarantined_count") == 10 and trial.get("excluded_count") == 1 and trial.get("unaccounted_count") == 0, {
    "validation": validation.get("status"),
    "trial": {key: trial.get(key) for key in ("status", "input_count", "published_count", "quarantined_count", "excluded_count", "unaccounted_count", "stage1", "stage2")},
})
source_c_expected = [record for record in expected if record["source"] == "SOURCE_C"]
compare_canonical(TRIAL / "canonical_trades.csv", source_c_expected, "source_c_trial")
compare_consumption(TRIAL / "consumption_book_currency.csv", expected_consumption(expected, {"SOURCE_C"}), "source_c_trial")
check("source_c_confirmed_currency_and_duplicate_dispositions", expected_by_key[("SOURCE_C", 13)]["status"] == "Quarantined" and expected_by_key[("SOURCE_C", 18)]["status"] == expected_by_key[("SOURCE_C", 19)]["status"] == "Quarantined" and expected_by_key[("SOURCE_C", 8)]["status"] == "Excluded", {
    "EU_currency_row_ordinal_13": expected_by_key[("SOURCE_C", 13)]["status"],
    "invalid_C014_group_ordinals_18_19": [expected_by_key[("SOURCE_C", ordinal)]["status"] for ordinal in (18, 19)],
    "normalized_equivalent_C007_row_ordinal_8": expected_by_key[("SOURCE_C", 8)]["status"],
})

# Re-check the historical A/B baseline and A/B lineage invariance in the final A/B/C run.
baseline_run = read_json(EVIDENCE / "baseline_ab_corrected" / "run.json")
check("ab_baseline_reconciliation_counts", baseline_run.get("status") == "success" and baseline_run.get("summary", {}).get("input_count") == 40 and baseline_run.get("summary", {}).get("published_count") == 32 and baseline_run.get("summary", {}).get("quarantined_count") == 7 and baseline_run.get("summary", {}).get("excluded_count") == 1 and baseline_run.get("summary", {}).get("unaccounted_count") == 0, {key: baseline_run.get("summary", {}).get(key) for key in ("input_count", "published_count", "quarantined_count", "excluded_count", "unaccounted_count")})
baseline_lineage, _ = read_csv(BASELINE / "lineage.csv")
final_ab_lineage = [row for row in lineage_rows if row["source_system"] in {"SOURCE_A", "SOURCE_B"}]
def stable_lineage(rows: list[dict[str, str]]) -> dict[tuple[str, int], tuple[str, str, str]]:
    return {
        (row["source_system"], int(row["source_ordinal"])): (
            row["trade_id"], row["final_disposition"], row["original_source_values"]
        )
        for row in rows
    }
check("ab_lineage_regression", stable_lineage(final_ab_lineage) == stable_lineage(baseline_lineage), {"baseline_rows": len(baseline_lineage), "final_ab_rows": len(final_ab_lineage)})

# Protect the official submission scope and demonstrate source-config reuse.
official_registry = read_json(ROOT / "config" / "registry.json")
official_sources = sorted(official_registry.get("sources", {}))
check("official_registry_ab_only", official_sources == ["SOURCE_A", "SOURCE_B"], {"sources": official_sources})
official_output, _ = read_csv(ROOT / "output" / "canonical_trades.csv")
official_output_sources = sorted({row["source_system"] for row in official_output})
check("official_root_output_ab_only", official_output_sources == ["SOURCE_A", "SOURCE_B"], {"sources": official_output_sources, "rows": len(official_output)})
compare_canonical(ROOT / "output" / "canonical_trades.csv", ab_expected, "official_output_ab")
compare_consumption(ROOT / "output" / "consumption_book_currency.csv", expected_consumption(expected, {"SOURCE_A", "SOURCE_B"}), "official_output_ab")
official_lineage, _ = read_csv(ROOT / "output" / "lineage.csv")
official_lineage_errors = []
for row in official_lineage:
    wanted = expected_by_key.get((row["source_system"], int(row["source_ordinal"])))
    if wanted is None or row["source_system"] not in {"SOURCE_A", "SOURCE_B"}:
        official_lineage_errors.append(f"unexpected lineage row {row['source_system']} {row['source_ordinal']}")
    elif row["final_disposition"] != wanted["status"] or json.loads(row["original_source_values"]) != wanted["raw"]:
        official_lineage_errors.append(f"lineage mismatch {row['source_system']} {row['source_ordinal']}")
check("official_output_lineage_ab_exact", not official_lineage_errors and len(official_lineage) == 40, {"rows": len(official_lineage), "mismatches": official_lineage_errors})
official_manifest = read_json(ROOT / "output" / "snapshot_manifest.json")
official_hash_errors = [name for name, digest in official_manifest["files"].items() if sha256(ROOT / "output" / name) != digest]
official_summary = read_json(ROOT / "output" / "execution_summary.json")
check("official_output_hashes_and_counts", not official_hash_errors and (official_summary["input_count"], official_summary["published_count"], official_summary["quarantined_count"], official_summary["excluded_count"], official_summary["unaccounted_count"]) == (40, 32, 7, 1, 0) and sorted(official_summary["sources"]) == ["SOURCE_A", "SOURCE_B"], {"snapshot_id": official_manifest["snapshot_id"], "hash_mismatches": official_hash_errors})
source_tokens = ("SOURCE_C", "Deal_Reference", "Trading_Desk", "Asset_Code", "Executed_Units", "Execution_Rate", "Settlement_Currency")
source_code_hits = []
for path in sorted((ROOT / "src" / "trade_data_product").rglob("*.py")):
    content = path.read_text(encoding="utf-8")
    for token in source_tokens:
        if token in content:
            source_code_hits.append(f"{path.relative_to(ROOT)}:{token}")
check("no_source_c_specific_production_code", not source_code_hits, {"matches": source_code_hits})

quarantined_ids = [
    {"source": record["source"], "ordinal": record["ordinal"], "trade_id": record["canonical"]["trade_id"]}
    for record in expected if record["status"] == "Quarantined"
]
excluded_ids = [
    {"source": record["source"], "ordinal": record["ordinal"], "trade_id": record["canonical"]["trade_id"], "retained_ordinal": record["retained_source_ordinal"]}
    for record in expected if record["status"] == "Excluded"
]
final_consumption, _ = read_csv(FINAL / "consumption_book_currency.csv")
result = {
    "verification_status": "passed" if not failures else "failed",
    "method": "Independent CSV/JSON/Decimal reconstruction using Python standard library only; no product processing imports.",
    "checks": checks,
    "failures": failures,
    "records_by_source_and_disposition": counts_by_source,
    "total_dispositions": {
        "input": len(expected),
        "published": expected_counts["Published"],
        "quarantined": expected_counts["Quarantined"],
        "excluded": expected_counts["Excluded"],
        "unaccounted": len(expected) - sum(expected_counts.values()),
    },
    "quarantined_identities": quarantined_ids,
    "excluded_identities": excluded_ids,
    "active_snapshot_id": active_manifest.get("snapshot_id"),
    "source_c_configuration_fingerprint": config_hash,
    "source_c_input_sha256": source_hash,
    "consumption": final_consumption,
    "official_registry_sources": official_sources,
    "official_root_output_sources": official_output_sources,
}
report_path = EVIDENCE / "independent_verification.json"
report_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps({
    "verification_status": result["verification_status"],
    "check_count": len(checks),
    "failed_checks": failures,
    "report": str(report_path.relative_to(ROOT)),
    "active_snapshot_id": result["active_snapshot_id"],
    "record_counts": result["total_dispositions"],
}, indent=2, sort_keys=True))
if failures:
    raise SystemExit(1)
