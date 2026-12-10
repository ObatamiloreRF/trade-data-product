"""Data-quality findings and record disposition helpers."""

from __future__ import annotations

from decimal import Decimal
from typing import Iterable, Mapping


def make_finding(source_system: str, source_row: object, trade_id: str, rule_id: str,
                 field_name: str, reason_code: str, original_value: object,
                 corrected_value: object = None, disposition: str = "Pending") -> dict[str, object]:
    return {
        "source_system": source_system,
        "source_row": source_row,
        "source_trade_id": trade_id,
        "rule_id": rule_id,
        "field_name": field_name,
        "reason_code": reason_code,
        "original_value": original_value,
        "corrected_value": corrected_value,
        "final_disposition": disposition,
    }


def evaluate_record(record: Mapping[str, object]) -> tuple[list[dict[str, object]], str]:
    """Evaluate approved structural rules and return findings plus provisional disposition."""
    findings: list[dict[str, object]] = []
    source_system = str(record["source_system"])
    source_row = record.get("__source_row")
    trade_id = str(record.get("trade_id") or "")

    for field in ("trade_id", "book", "instrument", "currency"):
        if not str(record.get(field) or "").strip():
            findings.append(make_finding(
                source_system, source_row, trade_id, "DQ-COMPLETE",
                field, "missing", record.get(field)
            ))

    numeric_errors = record.get("__numeric_errors") or {}
    for field in ("quantity", "price"):
        error = numeric_errors.get(field)
        if error:
            findings.append(make_finding(
                source_system, source_row, trade_id,
                "DQ-NUMERIC" if error == "invalid_numeric" else "DQ-COMPLETE",
                field, error, record.get(field)
            ))

    if len(str(record.get("currency") or "")) not in (0, 3):
        findings.append(make_finding(
            source_system, source_row, trade_id, "DQ-CURRENCY",
            "currency", "invalid_format", record.get("currency")
        ))

    return findings, ("Quarantined" if findings else "Published")


def evaluate_duplicates(records: list[dict[str, object]]) -> dict[tuple[str, str], dict[str, object]]:
    """Apply exact, conflicting and cross-source composite-key duplicate rules."""
    groups: dict[tuple[str, str], list[dict[str, object]]] = {}
    for record in records:
        trade_id = str(record.get("trade_id") or "")
        source = str(record["source_system"])
        if trade_id:
            groups.setdefault((source, trade_id), []).append(record)

    decisions: dict[tuple[str, str], dict[str, object]] = {}
    for key, group in groups.items():
        if len(group) == 1:
            decisions[key] = {"disposition": "single", "records": group}
            continue

        canonical_payloads = [
            tuple(record.get(field) for field in ("trade_id", "book", "instrument", "quantity", "price", "currency"))
            for record in group
        ]
        if len(set(canonical_payloads)) == 1:
            decisions[key] = {"disposition": "exact_duplicate", "records": group}
        else:
            decisions[key] = {"disposition": "conflicting_duplicate", "records": group}

    return decisions
