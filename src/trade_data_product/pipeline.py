"""Milestone 3 transformation, quality and disposition pipeline component."""

from __future__ import annotations

from typing import Iterable

from .adapters import read_source_csv
from .mappings import load_approved_mapping
from .quality import evaluate_duplicates, evaluate_record
from .transformation import transform_source_record


def process_sources(source_a: str, source_b: str, approved_mapping: str) -> dict[str, object]:
    """Transform and disposition supported source records without reconciliation or publication."""
    load_approved_mapping(approved_mapping)

    source_records = []
    source_records.extend(read_source_csv(source_a, "SOURCE_A"))
    source_records.extend(read_source_csv(source_b, "SOURCE_B"))

    candidates = [transform_source_record(record) for record in source_records]

    findings: list[dict[str, object]] = []
    provisional_dispositions: dict[int, str] = {}
    for index, candidate in enumerate(candidates):
        candidate_findings, disposition = evaluate_record(candidate)
        findings.extend(candidate_findings)
        provisional_dispositions[index] = disposition

    duplicate_decisions = evaluate_duplicates(candidates)

    published: list[dict[str, object]] = []
    quarantined: list[dict[str, object]] = []
    excluded: list[dict[str, object]] = []

    for index, candidate in enumerate(candidates):
        key = (str(candidate["source_system"]), str(candidate["trade_id"] or ""))
        duplicate = duplicate_decisions.get(key) if key[1] else None

        if duplicate and duplicate["disposition"] == "conflicting_duplicate":
            quarantined.append(candidate)
            continue

        if duplicate and duplicate["disposition"] == "exact_duplicate":
            representative = duplicate["records"][0]
            if candidate is representative:
                if provisional_dispositions[index] == "Published":
                    published.append(candidate)
                else:
                    quarantined.append(candidate)
            else:
                excluded.append(candidate)
            continue

        if provisional_dispositions[index] == "Quarantined":
            quarantined.append(candidate)
        else:
            published.append(candidate)

    return {
        "published": published,
        "quarantined": quarantined,
        "excluded": excluded,
        "findings": findings,
        "input_count": len(candidates),
    }
