"""Canonical publication and currency-safe consumption outputs."""

from __future__ import annotations

import csv
import hashlib
import json
import os
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Iterable, Mapping

from .financial import exact_abs, exact_sum


CANONICAL_FILE = "canonical_trades.csv"
CONSUMPTION_FILE = "consumption_book_currency.csv"
QUARANTINED_FILE = "quarantined_records.csv"
EXCLUDED_FILE = "excluded_records.csv"
FINDINGS_FILE = "quality_findings.csv"
LINEAGE_FILE = "lineage.csv"

CONSUMPTION_COLUMNS = ("book", "currency", "trade_count", "signed_traded_value", "gross_traded_value")
LINEAGE_COLUMNS = (
    "snapshot_id", "source_system", "source_file", "source_ordinal", "source_physical_start_line",
    "source_physical_line", "trade_id", "final_disposition", "original_source_values",
)
DISPOSITION_COLUMNS = (
    "source_system", "source_file", "source_ordinal", "source_physical_start_line", "source_physical_line",
    "trade_id", "book", "instrument", "units", "price", "currency", "trade_value",
    "finding_rule_ids", "reason_codes", "retained_source_ordinal",
)
FINDING_COLUMNS = (
    "finding_id", "snapshot_id", "source_system", "source_file", "source_ordinal", "source_physical_start_line",
    "source_physical_line", "rule_id", "field_name", "reason_code", "severity", "original_value",
    "normalized_value", "corrected_value", "group_association", "investigation_status", "final_disposition",
)

CANONICAL_COLUMNS = (
    "trade_id",
    "source_system",
    "book",
    "instrument",
    "units",
    "price",
    "currency",
    "trade_value",
)


def decimal_text(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, Decimal):
        return str(value)
    return str(value)


def write_canonical_csv(records: Iterable[Mapping[str, object]], path: str | Path) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CANONICAL_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for record in records:
            writer.writerow({name: decimal_text(record.get(name)) for name in CANONICAL_COLUMNS})


def aggregate_traded_value(records: Iterable[Mapping[str, object]]) -> list[dict[str, object]]:
    """Aggregate signed and gross trade values by book and currency with exact Decimal utilities."""
    groups: dict[tuple[str, str], list[Decimal]] = {}

    for record in records:
        key = (str(record.get("book") or ""), str(record.get("currency") or ""))
        value = record.get("trade_value")
        if isinstance(value, Decimal):
            groups.setdefault(key, []).append(value)

    totals: list[dict[str, object]] = []
    for key in sorted(groups):
        values = groups[key]
        totals.append({
            "book": key[0],
            "currency": key[1],
            "trade_count": len(values),
            "signed_traded_value": exact_sum(values),
            "gross_traded_value": exact_sum([exact_abs(value) for value in values]),
        })

    return totals


def write_consumption_csv(records: Iterable[Mapping[str, object]], path: str | Path) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = (
        "book",
        "currency",
        "trade_count",
        "signed_traded_value",
        "gross_traded_value",
    )
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for record in records:
            writer.writerow({
                "book": record["book"],
                "currency": record["currency"],
                "trade_count": record["trade_count"],
                "signed_traded_value": decimal_text(record["signed_traded_value"]),
                "gross_traded_value": decimal_text(record["gross_traded_value"]),
            })


def file_sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _record_key(record: Mapping[str, object]) -> tuple[str, int]:
    return (str(record["source_system"]), int(record["__source_ordinal"]))


def _relative_source_file(record: Mapping[str, object], base_dir: str | Path) -> str:
    return os.path.relpath(str(record.get("__source_file")), str(base_dir)).replace(os.sep, "/")


def _write_rows(path: Path, columns: Iterable[str], rows: Iterable[Mapping[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns), extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _original_source_values(record: Mapping[str, object]) -> str:
    raw = record.get("__raw_source_attributes") or {}
    values = {name: value for name, value in raw.items() if not name.startswith("__") and name != "source_system"}
    return json.dumps(values, ensure_ascii=False)


def write_candidate_outputs(result: Mapping[str, object], snapshot_id: str, directory: str | Path,
                            base_dir: str | Path) -> dict[str, str]:
    """Serialize every candidate output from one processing result; return SHA-256 per file."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)

    dispositions = (("Published", result["published"]), ("Quarantined", result["quarantined"]), ("Excluded", result["excluded"]))
    ordered = sorted(
        ((name, record) for name, group in dispositions for record in group),
        key=lambda item: _record_key(item[1]),
    )
    published = [record for name, record in ordered if name == "Published"]

    findings_by_record: dict[tuple[str, int], list[Mapping[str, object]]] = defaultdict(list)
    for finding in result["findings"]:
        findings_by_record[(str(finding["source_system"]), int(finding["source_ordinal"]))].append(finding)

    write_canonical_csv(published, directory / CANONICAL_FILE)
    write_consumption_csv(aggregate_traded_value(published), directory / CONSUMPTION_FILE)

    for name, file_name in (("Quarantined", QUARANTINED_FILE), ("Excluded", EXCLUDED_FILE)):
        rows = []
        for disposition, record in ordered:
            if disposition != name:
                continue
            record_findings = findings_by_record.get(_record_key(record), [])
            retained = next((f.get("representative_source_ordinal") for f in record_findings if f.get("representative_source_ordinal") is not None), "")
            rows.append({
                **{field: decimal_text(record.get(field)) for field in CANONICAL_COLUMNS},
                "source_file": _relative_source_file(record, base_dir),
                "source_ordinal": record["__source_ordinal"],
                "source_physical_start_line": record.get("__source_physical_start_line"),
                "source_physical_line": record.get("__source_physical_line"),
                "finding_rule_ids": ";".join(str(f["rule_id"]) for f in record_findings),
                "reason_codes": ";".join(str(f["reason_code"]) for f in record_findings),
                "retained_source_ordinal": retained,
            })
        _write_rows(directory / file_name, DISPOSITION_COLUMNS, rows)

    finding_rows = []
    for number, finding in enumerate(result["findings"], start=1):
        group = finding.get("group_association")
        finding_rows.append({
            **{name: decimal_text(finding.get(name)) for name in FINDING_COLUMNS},
            "finding_id": f"{snapshot_id}-F{number:05d}",
            "snapshot_id": snapshot_id,
            "source_file": os.path.relpath(str(finding.get("source_file")), str(base_dir)).replace(os.sep, "/"),
            "group_association": "|".join(group) if isinstance(group, tuple) else "",
        })
    _write_rows(directory / FINDINGS_FILE, FINDING_COLUMNS, finding_rows)

    lineage_rows = [{
        "snapshot_id": snapshot_id,
        "source_system": record["source_system"],
        "source_file": _relative_source_file(record, base_dir),
        "source_ordinal": record["__source_ordinal"],
        "source_physical_start_line": record.get("__source_physical_start_line"),
        "source_physical_line": record.get("__source_physical_line"),
        "trade_id": record.get("trade_id") or "",
        "final_disposition": name,
        "original_source_values": _original_source_values(record),
    } for name, record in ordered]
    _write_rows(directory / LINEAGE_FILE, LINEAGE_COLUMNS, lineage_rows)

    return {
        name: file_sha256(directory / name)
        for name in (CANONICAL_FILE, CONSUMPTION_FILE, QUARANTINED_FILE, EXCLUDED_FILE, FINDINGS_FILE, LINEAGE_FILE)
    }
