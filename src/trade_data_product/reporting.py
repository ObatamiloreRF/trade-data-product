"""Quality finding and exception output helpers."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, Mapping


COLUMNS = (
    "source_system",
    "source_row",
    "source_trade_id",
    "rule_id",
    "field_name",
    "reason_code",
    "original_value",
    "corrected_value",
    "final_disposition",
)


def write_findings_csv(findings: Iterable[Mapping[str, object]], path: str | Path) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for finding in findings:
            writer.writerow({name: finding.get(name, "") for name in COLUMNS})
