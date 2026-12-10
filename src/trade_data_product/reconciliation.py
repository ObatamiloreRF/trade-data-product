"""Reconciliation and exception reporting."""

from __future__ import annotations

from typing import Iterable, Mapping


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
