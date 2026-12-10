"""End-to-end local command-line pipeline."""

from __future__ import annotations

import json
from pathlib import Path

from .pipeline import process_sources
from .publication import aggregate_traded_value, write_canonical_csv, write_consumption_csv
from .reconciliation import reconcile_records
from .reporting import write_findings_csv


def run_product(source_a: str, source_b: str, approved_mapping: str,
                output_dir: str = "output") -> dict[str, object]:
    result = process_sources(source_a, source_b, approved_mapping)

    published = result["published"]
    quarantined = result["quarantined"]
    excluded = result["excluded"]

    reconciliation = reconcile_records(
        int(result["input_count"]), published, quarantined, excluded
    )

    output_path = Path(output_dir)
    write_canonical_csv(published, output_path / "canonical_trades.csv")
    write_findings_csv(result["findings"], output_path / "quality_findings.csv")

    quarantined_path = output_path / "quarantined_records.csv"
    write_canonical_csv(quarantined, quarantined_path)

    excluded_path = output_path / "excluded_records.csv"
    write_canonical_csv(excluded, excluded_path)

    consumption = aggregate_traded_value(published)
    write_consumption_csv(consumption, output_path / "consumption_book_currency.csv")

    (output_path / "execution_summary.json").write_text(
        json.dumps(reconciliation, indent=2) + "\n",
        encoding="utf-8",
    )

    return {**result, "reconciliation": reconciliation, "consumption": consumption}
