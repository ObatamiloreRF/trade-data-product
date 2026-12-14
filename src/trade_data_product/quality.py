"""M2 data-quality findings, DD-09 conflict precedence and duplicate handling."""

from __future__ import annotations

from decimal import Decimal
from typing import Mapping

SUPPORTED_CURRENCIES = {"USD", "CAD", "GBP", "EUR"}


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
        "severity": "high",
        "original_value": original_value,
        "normalized_value": None,
        "corrected_value": corrected_value,
        "final_disposition": disposition,
        "source_file": None,
        "source_ordinal": None,
        "source_physical_line": None,
        "source_physical_start_line": None,
        "group_association": None,
        "investigation_status": "unresolved" if disposition == "Pending" else "not_required",
    }


def evaluate_record(record: Mapping[str, object]) -> tuple[list[dict[str, object]], str]:
    findings: list[dict[str, object]] = []
    source_system = str(record["source_system"])
    source_row = record.get("__source_row")
    trade_id = str(record.get("trade_id") or "")
    original_values = record.get("__original_values")
    normalized_values = record.get("__normalized_values")
    if not isinstance(original_values, dict):
        original_values = {}
    if not isinstance(normalized_values, dict):
        normalized_values = {}

    def add(rule_id: str, field: str, reason: str, original: object, normalized: object = None) -> None:
        finding = make_finding(source_system, source_row, trade_id, rule_id, field, reason, original)
        finding.update({
            "normalized_value": normalized,
            "source_file": record.get("__source_file"),
            "source_ordinal": record.get("__source_ordinal"),
            "source_physical_line": record.get("__source_physical_line"),
            "source_physical_start_line": record.get("__source_physical_start_line"),
            "investigation_status": "not_required",
        })
        findings.append(finding)

    for field in ("trade_id", "book", "instrument", "currency"):
        if not str(record.get(field) or "").strip():
            add("DQ-COMPLETE", field, "missing", original_values.get(field), normalized_values.get(field))

    numeric_errors = record.get("__numeric_errors") or {}
    if numeric_errors.get("units"):
        add("DQ-NUMERIC", "units", numeric_errors["units"], original_values.get("units"), normalized_values.get("units"))
    if numeric_errors.get("price"):
        add("DQ-NUMERIC", "price", numeric_errors["price"], original_values.get("price"), normalized_values.get("price"))

    units = record.get("units")
    if isinstance(units, Decimal) and units.is_finite() and units == 0:
        add("DQ-BOUNDARY", "units", "zero_units", original_values.get("units"), units)

    price = record.get("price")
    if isinstance(price, Decimal) and price.is_finite() and price <= 0:
        add("DQ-BOUNDARY", "price", "nonpositive_price", original_values.get("price"), price)

    currency = str(record.get("currency") or "")
    if currency and currency not in SUPPORTED_CURRENCIES:
        add("DQ-CURRENCY", "currency", "unsupported_currency", original_values.get("currency"), currency)

    if record.get("__trade_value_error"):
        add("DQ-FINANCIAL", "trade_value", "unsupported_arithmetic", None, None)

    disposition = "Quarantined" if findings else "Published"
    for finding in findings:
        finding["final_disposition"] = disposition
    record["__quality_disposition"] = disposition
    return findings, disposition


def record_is_valid_for_duplicate_evaluation(record: Mapping[str, object]) -> bool:
    if not str(record.get("trade_id") or "").strip():
        return False
    if not str(record.get("book") or "").strip() or not str(record.get("instrument") or "").strip():
        return False
    if str(record.get("currency") or "") not in SUPPORTED_CURRENCIES:
        return False
    units = record.get("units")
    price = record.get("price")
    if not isinstance(units, Decimal) or not isinstance(price, Decimal):
        return False
    if not units.is_finite() or not price.is_finite() or units == 0 or price <= 0:
        return False
    if record.get("__trade_value_error"):
        return False
    return True


def evaluate_duplicates(records: list[dict[str, object]]) -> dict[tuple[str, str], dict[str, object]]:
    groups: dict[tuple[str, str], list[dict[str, object]]] = {}
    for record in records:
        trade_id = str(record.get("trade_id") or "").strip()
        if trade_id:
            groups.setdefault((str(record["source_system"]), trade_id), []).append(record)

    decisions: dict[tuple[str, str], dict[str, object]] = {}
    for key, group in groups.items():
        if len(group) == 1:
            decisions[key] = {"disposition": "single", "records": group}
            continue

        if any(not record_is_valid_for_duplicate_evaluation(record) for record in group):
            decisions[key] = {"disposition": "conflicting_duplicate", "records": group}
            continue

        payloads = [
            tuple(record.get(field) for field in ("trade_id", "book", "instrument", "units", "price", "currency"))
            for record in group
        ]
        if len(set(payloads)) == 1:
            representative = min(group, key=lambda record: int(record.get("__source_ordinal") or 0))
            decisions[key] = {"disposition": "exact_duplicate", "records": group, "representative": representative}
        else:
            decisions[key] = {"disposition": "conflicting_duplicate", "records": group}

    return decisions
