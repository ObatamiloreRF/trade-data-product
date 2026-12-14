"""Command-line interface: init, run (Workflow A) and inspect."""

from __future__ import annotations

import argparse
import sys

from .workflow import inspect_workspace, run_workflow_a
from .workspace import WorkspaceInitializationError, initialize_workspace


def _print_summary(summary: dict[str, object], consumption: list[dict[str, str]]) -> None:
    print(f"Input {summary['input_count']} | Published {summary['published_count']} | "
          f"Quarantined {summary['quarantined_count']} | Excluded {summary['excluded_count']} | "
          f"Unaccounted {summary['unaccounted_count']}")
    print(f"Findings {summary['finding_count']} | Corrections {summary['correction_count']}")
    print("Consumption (book, currency, trade_count, signed_traded_value, gross_traded_value):")
    for row in consumption:
        print(f"  {row['book']}, {row['currency']}, {row['trade_count']}, {row['signed_traded_value']}, {row['gross_traded_value']}")


def _init(args: argparse.Namespace) -> int:
    try:
        result = initialize_workspace(args.workspace, template_root=args.template_root)
    except (WorkspaceInitializationError, ValueError, FileNotFoundError) as exc:
        print(f"Initialization failed: {exc}", file=sys.stderr)
        return 1
    print(f"Initialized workspace: {args.workspace}")
    print("Registered sources: " + ", ".join(f"{name} ({count} records)" for name, count in result["source_record_counts"].items()))
    print(f"Next: python -m trade_data_product run {args.workspace}")
    return 0


def _run(args: argparse.Namespace) -> int:
    report = run_workflow_a(args.workspace)
    if report["status"] != "success":
        print(f"Workflow A failed at stage '{report['failed_stage']}': {report['error']}", file=sys.stderr)
        print(f"Active snapshot: {report.get('active_snapshot_id') or 'none'} ({report.get('publication_status', 'not_activated')})", file=sys.stderr)
        return 1
    print("Workflow A: success")
    print(f"Snapshot: {report['snapshot_id']} ({report['snapshot_directory']})")
    print(f"Reconciliation: record stage {report['stage1']} | candidate output stage {report['stage2']}")
    _print_summary(report["summary"], report["consumption"])
    return 0


def _inspect(args: argparse.Namespace) -> int:
    try:
        result = inspect_workspace(args.workspace)
    except FileNotFoundError as exc:
        print(f"Inspect failed: {exc}", file=sys.stderr)
        return 1
    print(f"Active snapshot: {result['active_snapshot_id']} ({result['snapshot_directory']}), activated {result['activated_utc']}")
    print(f"Integrity: {result['integrity']}")
    print("Files: " + ", ".join(result["files"]))
    _print_summary(result["summary"], result["consumption"])
    return 0 if result["integrity"] == "verified" else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m trade_data_product", description="Trade Data Product")
    commands = parser.add_subparsers(dest="command", required=True)

    init = commands.add_parser("init", help="create a clean A/B baseline operational workspace")
    init.add_argument("workspace")
    init.add_argument("--template-root", default=".", help="repository root containing baseline reference data and approved configuration")
    init.set_defaults(handler=_init)

    run = commands.add_parser("run", help="execute Workflow A against a workspace")
    run.add_argument("workspace")
    run.set_defaults(handler=_run)

    inspect = commands.add_parser("inspect", help="inspect the active snapshot of a workspace")
    inspect.add_argument("workspace")
    inspect.set_defaults(handler=_inspect)

    args = parser.parse_args(argv)
    return args.handler(args)
