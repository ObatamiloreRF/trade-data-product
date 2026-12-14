"""Stage 1 (record/financial) and Stage 2 (serialized candidate output) reconciliation."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable, Mapping

from .financial import exact_abs, exact_multiply, exact_sum
from .publication import (
    CANONICAL_COLUMNS, CANONICAL_FILE, CONSUMPTION_COLUMNS, CONSUMPTION_FILE, DISPOSITION_COLUMNS,
    EXCLUDED_FILE, FINDING_COLUMNS, FINDINGS_FILE, LINEAGE_COLUMNS, LINEAGE_FILE, QUARANTINED_FILE, file_sha256,
)
from .quality import SUPPORTED_CURRENCIES
from .transformation import normalize_currency, parse_decimal

DISPOSITIONS = ("Published", "Quarantined", "Excluded")
EQUIVALENCE_FIELDS = ("trade_id", "book", "instrument", "units", "price", "currency")


def reconcile_records(input_count: int, published: Iterable[Mapping[str, object]],
                      quarantined: Iterable[Mapping[str, object]],
                      excluded: Iterable[Mapping[str, object]]) -> dict[str, object]:
    published_count = len(list(published))
    quarantined_count = len(list(quarantined))
    excluded_count = len(list(excluded))
    disposition_count = published_count + quarantined_count + excluded_count

    return {
        "input_count": input_count,
        "published_count": published_count,
        "quarantined_count": quarantined_count,
        "excluded_count": excluded_count,
        "disposition_count": disposition_count,
        "reconciled": disposition_count == input_count,
        "unaccounted_count": input_count - disposition_count,
    }


def _check(checks: list[dict[str, object]], name: str, failures: list[str]) -> None:
    checks.append({
        "check": name,
        "status": "failed" if failures else "passed",
        "failure_count": len(failures),
        "failures": failures[:20],
    })


def _status(checks: list[dict[str, object]]) -> str:
    return "failed" if any(check["status"] == "failed" for check in checks) else "passed"


def _same_decimal(left: object, right: object) -> bool:
    return isinstance(left, Decimal) and isinstance(right, Decimal) and str(left) == str(right)


def _target_columns(config: Mapping[str, object]) -> dict[str, str]:
    return {mapping["target"]: column for column, mapping in config["mappings"].items()}


def _expected_canonical(raw: Mapping[str, object], config: Mapping[str, object]) -> dict[str, object]:
    """Re-derive canonical attributes directly from original source values and the approved mapping."""
    columns = _target_columns(config)
    expected: dict[str, object] = {}
    for target in ("trade_id", "book", "instrument"):
        expected[target] = str(raw.get(columns[target]) or "").strip()
    expected["currency"] = normalize_currency(raw.get(columns["currency"]))
    expected["units"] = parse_decimal(raw.get(columns["units"]))[0]
    expected["price"] = parse_decimal(raw.get(columns["price"]))[0]
    return expected


# ---------------------------------------------------------------------------
# Stage 1
# ---------------------------------------------------------------------------

def reconcile_stage1(result: Mapping[str, object]) -> dict[str, object]:
    """Reconcile processed records against source accountability, mappings, finances and dispositions."""
    sources = result["sources"]
    configs = result["verified_configs"]
    records = [(name, record) for name, key in zip(DISPOSITIONS, ("published", "quarantined", "excluded")) for record in result[key]]
    checks: list[dict[str, object]] = []

    failures: list[str] = []
    for source, info in sources.items():
        ordinals = sorted(r["__source_ordinal"] for _, r in records
                          if r.get("source_system") == source and isinstance(r.get("__source_ordinal"), int))
        if ordinals != list(range(1, int(info["record_count"]) + 1)):
            failures.append(f"{source}: processed ordinals do not cover the {info['record_count']} source records exactly")
    for _, record in records:
        source = record.get("source_system")
        if source not in sources:
            failures.append(f"Record from unregistered source: {source}")
        elif record.get("__source_file") != sources[source]["input_file"]:
            failures.append(f"{source} ordinal {record.get('__source_ordinal')}: source file identity mismatch")
    _check(checks, "source_accountability", failures)

    failures = []
    seen: dict[tuple[object, object], int] = defaultdict(int)
    for name, record in records:
        seen[(record.get("source_system"), record.get("__source_ordinal"))] += 1
        if record.get("__final_disposition") != name:
            failures.append(f"{record.get('source_system')} ordinal {record.get('__source_ordinal')}: disposition list differs from recorded disposition")
    failures += [f"{key}: appears {count} times across dispositions" for key, count in seen.items() if count != 1]
    _check(checks, "exactly_one_disposition", failures)

    expected_total = sum(int(info["record_count"]) for info in sources.values())
    failures = []
    if not (int(result["input_count"]) == len(records) == expected_total):
        failures.append(f"input {result['input_count']} != dispositions {len(records)} != source records {expected_total}")
    _check(checks, "disposition_equation", failures)

    failures = []
    for _, record in records:
        label = f"{record.get('source_system')} ordinal {record.get('__source_ordinal')}"
        config = configs.get(record.get("source_system"))
        raw = record.get("__raw_source_attributes")
        if config is None or not isinstance(raw, dict):
            failures.append(f"{label}: missing source configuration or original values")
            continue
        for field, expected in _expected_canonical(raw, config).items():
            actual = record.get(field)
            same = _same_decimal(actual, expected) if isinstance(expected, Decimal) else (actual == expected and expected is not None) or (expected is None and actual is None)
            if not same:
                failures.append(f"{label}: canonical {field} does not match the source row")
    _check(checks, "canonical_attribute_association", failures)

    failures = []
    for name, record in records:
        if name != "Published":
            continue
        label = f"{record.get('source_system')} {record.get('trade_id')}"
        units, price, value = record.get("units"), record.get("price"), record.get("trade_value")
        if not (isinstance(units, Decimal) and isinstance(price, Decimal) and isinstance(value, Decimal)
                and units.is_finite() and price.is_finite() and units != 0 and price > 0):
            failures.append(f"{label}: published record lacks valid exact financial values")
        elif not _same_decimal(value, exact_multiply(units, price)):
            failures.append(f"{label}: trade_value differs from units * price")
        if record.get("currency") not in SUPPORTED_CURRENCIES:
            failures.append(f"{label}: unsupported currency published")
    _check(checks, "published_financial_integrity", failures)

    failures = []
    published_keys: dict[tuple[object, object], int] = defaultdict(int)
    for name, record in records:
        if name == "Published":
            published_keys[(record.get("source_system"), record.get("trade_id"))] += 1
    failures += [f"{key}: published {count} times" for key, count in published_keys.items() if count != 1]
    failures += [f"{record.get('source_system')} ordinal {record.get('__source_ordinal')}: missing identifier not quarantined"
                 for name, record in records if not str(record.get("trade_id") or "") and name != "Quarantined"]
    _check(checks, "published_identity_uniqueness", failures)

    failures = []
    groups: dict[tuple[object, object], list[tuple[str, Mapping[str, object]]]] = defaultdict(list)
    for name, record in records:
        if str(record.get("trade_id") or ""):
            groups[(record.get("source_system"), record.get("trade_id"))].append((name, record))
    for key, members in groups.items():
        if len(members) < 2:
            continue
        all_valid = all(record.get("__quality_disposition") == "Published" for _, record in members)
        equivalent = len({tuple(record.get(field) for field in EQUIVALENCE_FIELDS) for _, record in members}) == 1
        names = sorted(name for name, _ in members)
        if all_valid and equivalent:
            if names != ["Excluded"] * (len(members) - 1) + ["Published"]:
                failures.append(f"{key}: equivalent duplicates must retain one Published record and Exclude the rest")
        elif any(name != "Quarantined" for name in names):
            failures.append(f"{key}: unresolved or invalid identifier group must quarantine every member")
    _check(checks, "identifier_group_decisions", failures)

    failures = []
    dispositions = {(r.get("source_system"), r.get("__source_ordinal")): name for name, r in records}
    finding_keys = set()
    for finding in result["findings"]:
        key = (finding.get("source_system"), finding.get("source_ordinal"))
        finding_keys.add(key)
        if key not in dispositions:
            failures.append(f"Finding references unknown record {key}")
        elif finding.get("final_disposition") != dispositions[key]:
            failures.append(f"Finding for {key} disagrees with final disposition")
    for key, name in dispositions.items():
        if name == "Published" and key in finding_keys:
            failures.append(f"{key}: published record has quality findings")
        if name != "Published" and key not in finding_keys:
            failures.append(f"{key}: {name} record has no finding")
    _check(checks, "findings_and_dispositions", failures)

    counts = {name: sum(1 for item, _ in records if item == name) for name in DISPOSITIONS}
    return {
        "stage": "record_reconciliation",
        "status": _status(checks),
        "input_count": int(result["input_count"]),
        "published_count": counts["Published"],
        "quarantined_count": counts["Quarantined"],
        "excluded_count": counts["Excluded"],
        "unaccounted_count": int(result["input_count"]) - len(records),
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# Stage 2
# ---------------------------------------------------------------------------

def _read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def _decimal(text: str) -> Decimal | None:
    try:
        value = Decimal(text)
    except (InvalidOperation, ValueError):
        return None
    return value if value.is_finite() and str(value) == text else None


def reconcile_stage2(candidate_dir: str | Path, snapshot_id: str, result: Mapping[str, object],
                     file_hashes: Mapping[str, str]) -> dict[str, object]:
    """Reconcile serialized candidate outputs against lineage, mappings and each other."""
    directory = Path(candidate_dir)
    configs = result["verified_configs"]
    sources = result["sources"]
    checks: list[dict[str, object]] = []

    failures = [f"{name}: content differs from generated candidate" for name, digest in file_hashes.items()
                if not (directory / name).is_file() or file_sha256(directory / name) != digest]
    if directory.name != snapshot_id:
        failures.append("Candidate directory identity differs from snapshot identity")
    _check(checks, "candidate_integrity_and_identity", failures)
    if failures:
        return {"stage": "candidate_output_reconciliation", "status": "failed", "checks": checks}

    canonical_header, canonical = _read_csv(directory / CANONICAL_FILE)
    consumption_header, consumption = _read_csv(directory / CONSUMPTION_FILE)
    lineage_header, lineage = _read_csv(directory / LINEAGE_FILE)
    findings_header, findings = _read_csv(directory / FINDINGS_FILE)
    quarantined_header, quarantined = _read_csv(directory / QUARANTINED_FILE)
    excluded_header, excluded = _read_csv(directory / EXCLUDED_FILE)

    headers = [
        (canonical_header, CANONICAL_COLUMNS), (consumption_header, CONSUMPTION_COLUMNS), (lineage_header, LINEAGE_COLUMNS),
        (findings_header, FINDING_COLUMNS), (quarantined_header, DISPOSITION_COLUMNS), (excluded_header, DISPOSITION_COLUMNS),
    ]
    failures = [f"Unexpected output schema: {actual}" for actual, expected in headers if actual != list(expected)]
    _check(checks, "output_schemas", failures)

    failures = []
    keys: set[tuple[str, str]] = set()
    for row in canonical:
        label = f"{row['source_system']} {row['trade_id']}"
        units, price, value = _decimal(row["units"]), _decimal(row["price"]), _decimal(row["trade_value"])
        if units is None or price is None or value is None:
            failures.append(f"{label}: financial value is not exact finite Decimal text")
            continue
        if units == 0 or price <= 0 or row["currency"] not in SUPPORTED_CURRENCIES:
            failures.append(f"{label}: published record violates financial or currency rules")
        if str(exact_multiply(units, price)) != row["trade_value"]:
            failures.append(f"{label}: serialized trade_value differs from units * price")
        if (row["source_system"], row["trade_id"]) in keys or not row["trade_id"]:
            failures.append(f"{label}: duplicate or missing published identity")
        keys.add((row["source_system"], row["trade_id"]))
    _check(checks, "canonical_serialized_values", failures)

    failures = []
    published_lineage = {(r["source_system"], r["trade_id"]): r for r in lineage if r["final_disposition"] == "Published"}
    if len(published_lineage) != len(canonical) or set(published_lineage) != keys:
        failures.append("Canonical rows and published lineage records do not match")
    for row in canonical:
        source = published_lineage.get((row["source_system"], row["trade_id"]))
        config = configs.get(row["source_system"])
        if source is None or config is None:
            continue
        expected = _expected_canonical(json.loads(source["original_source_values"]), config)
        for field, value in expected.items():
            text = str(value) if value is not None else None
            if row[field] != text:
                failures.append(f"{row['source_system']} {row['trade_id']}: {field} does not match its source row")
    _check(checks, "canonical_source_reassociation", failures)

    failures = []
    counts = {name: sum(1 for r in lineage if r["final_disposition"] == name) for name in DISPOSITIONS}
    lineage_keys = {(r["source_system"], int(r["source_ordinal"])) for r in lineage}
    if len(lineage_keys) != len(lineage):
        failures.append("Lineage contains duplicate source records")
    if (counts["Published"], counts["Quarantined"], counts["Excluded"]) != (len(canonical), len(quarantined), len(excluded)):
        failures.append("Disposition output row counts differ from lineage")
    if len(lineage) != int(result["input_count"]):
        failures.append("Lineage record count differs from input count")
    for source, info in sources.items():
        if sum(1 for r in lineage if r["source_system"] == source) != int(info["record_count"]):
            failures.append(f"{source}: lineage record count differs from source record count")
    disposition_by_key = {(r["source_system"], int(r["source_ordinal"])): r["final_disposition"] for r in lineage}
    finding_keys = set()
    for row in findings:
        key = (row["source_system"], int(row["source_ordinal"]))
        finding_keys.add(key)
        if disposition_by_key.get(key) != row["final_disposition"]:
            failures.append(f"Finding {row['finding_id']} disagrees with lineage disposition")
    failures += [f"{key}: non-published record has no finding" for key, name in disposition_by_key.items()
                 if name != "Published" and key not in finding_keys]
    for name, rows in (("Quarantined", quarantined), ("Excluded", excluded)):
        output_keys = {(r["source_system"], int(r["source_ordinal"])) for r in rows}
        if output_keys != {key for key, value in disposition_by_key.items() if value == name}:
            failures.append(f"{name} output membership differs from lineage")
    _check(checks, "disposition_and_finding_outputs", failures)

    failures = [f"{name} output carries a different snapshot identity" for name, rows in (("lineage", lineage), ("findings", findings))
                if any(r["snapshot_id"] != snapshot_id for r in rows)]
    _check(checks, "snapshot_identity", failures)

    failures = []
    groups: dict[tuple[str, str], list[Decimal]] = defaultdict(list)
    for row in canonical:
        value = _decimal(row["trade_value"])
        if value is not None:
            groups[(row["book"], row["currency"])].append(value)
    consumption_keys = [(r["book"], r["currency"]) for r in consumption]
    if consumption_keys != sorted(consumption_keys) or len(set(consumption_keys)) != len(consumption_keys):
        failures.append("Consumption groups are not unique and deterministically ordered")
    if set(consumption_keys) != set(groups):
        failures.append("Consumption book/currency groups differ from canonical output")
    if sum(int(r["trade_count"]) for r in consumption) != len(canonical):
        failures.append("Consumption trade counts do not cover the canonical output")
    for row in consumption:
        values = groups.get((row["book"], row["currency"]), [])
        if row["currency"] not in SUPPORTED_CURRENCIES:
            failures.append(f"{row['book']}/{row['currency']}: unsupported currency group")
        if (row["trade_count"] != str(len(values))
                or row["signed_traded_value"] != str(exact_sum(values))
                or row["gross_traded_value"] != str(exact_sum([exact_abs(v) for v in values]))):
            failures.append(f"{row['book']}/{row['currency']}: consumption measures differ from canonical values")
    _check(checks, "consumption_reconciliation", failures)

    return {"stage": "candidate_output_reconciliation", "status": _status(checks), "checks": checks}
