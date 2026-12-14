"""Command-line interface: init, run (Workflow A) and inspect."""

from __future__ import annotations

import argparse
import sys

from .onboarding import OnboardingError, profile_dataset, register_decision, trial_candidate, validate_candidate
from .profiling import SourceStructureError
from .registry import RegistryValidationError
from .snapshot import WriterLockError
from .workflow import inspect_workspace, run_workflow_a
from .workspace import WorkspaceInitializationError, initialize_workspace

ONBOARDING_ERRORS = (OnboardingError, SourceStructureError, RegistryValidationError, WriterLockError, FileNotFoundError, ValueError)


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


def _onboarding(action):
    def handler(args: argparse.Namespace) -> int:
        try:
            return action(args)
        except ONBOARDING_ERRORS as exc:
            print(f"{args.command} failed: {exc}", file=sys.stderr)
            return 1
    return handler


def _profile(args: argparse.Namespace) -> int:
    profile = profile_dataset(args.workspace, args.dataset, args.source_id)
    print(f"Profiled {args.source_id} (unapproved): {profile['record_count']} records, {len(profile['header'])} columns")
    print(f"Dataset preserved unchanged at {profile['input_file']} (SHA-256 {profile['input_sha256']})")
    print(f"Profile evidence: evidence/trials/{args.source_id}/profile.json")
    print(f"Next: author {profile['canonical_contract']['proposed_configuration_file']} and {profile['canonical_contract']['recommendation_file']} "
          "(see .github/prompts/onboard-source.prompt.md), then run validate")
    return 0


def _validate(args: argparse.Namespace) -> int:
    result = validate_candidate(args.workspace, args.source_id)
    print(f"Validation {result['status']} for {args.source_id}; configuration SHA-256 {result['configuration_fingerprint']}")
    for finding in result["findings"]:
        print(f"  - {finding}")
    return 0 if result["status"] == "passed" else 1


def _trial(args: argparse.Namespace) -> int:
    trial = trial_candidate(args.workspace, args.source_id)
    print(f"Trial {trial['status']} for {args.source_id}; configuration SHA-256 {trial['configuration_fingerprint']}")
    if trial["status"] != "passed":
        print(f"  {trial.get('error') or 'reconciliation did not pass: record stage ' + trial['stage1'] + ', output stage ' + trial['stage2']}")
        return 1
    print(f"Input {trial['input_count']} | Published {trial['published_count']} | Quarantined {trial['quarantined_count']} | "
          f"Excluded {trial['excluded_count']} | Unaccounted {trial['unaccounted_count']}")
    print(f"Findings by rule: {trial['findings_by_rule'] or 'none'}")
    for row in trial["consumption"]:
        print(f"  {row['book']}, {row['currency']}, {row['trade_count']}, {row['signed_traded_value']}, {row['gross_traded_value']}")
    review = trial["review"]
    print(f"Recommendation {review['proposal_id']} (authoring: {review['authoring']}; generated_by: {review['generated_by']})")
    for label, items in (("Uncertainty", review["uncertainties"]), ("Clarification question", review["clarification_questions"])):
        for item in items:
            print(f"  {label}: {item}")
    print(f"Trial outputs are isolated under {trial['outputs']}; nothing was registered or activated.")
    print("To approve exactly this configuration, a human reviewer runs:")
    print(f"  python -m trade_data_product register {args.workspace} --source-id {args.source_id} --decision approve "
          f"--reviewer \"<reviewer name>\" --approve-fingerprint {trial['configuration_fingerprint']}")
    return 0


def _register(args: argparse.Namespace) -> int:
    result = register_decision(args.workspace, args.source_id, args.decision, args.reviewer, args.approve_fingerprint,
                               args.clarification, args.reason)
    if result["outcome"] == "registered":
        print(f"Registered {args.source_id}: {result['approved_configuration']} (SHA-256 {result['configuration_fingerprint']})")
        print(f"Approval evidence: {result['approval_evidence']}; operational input: {result['operational_input']}")
        print(f"Next: python -m trade_data_product run {args.workspace}")
    else:
        print(f"Rejection recorded for {args.source_id}; the source was not registered.")
    return 0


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

    profile = commands.add_parser("profile", help="Workflow B: preserve and profile an unfamiliar dataset")
    profile.add_argument("workspace")
    profile.add_argument("dataset")
    profile.add_argument("--source-id", required=True, help="unapproved source identity, e.g. NEW_SOURCE")
    profile.set_defaults(handler=_onboarding(_profile))

    for name, help_text, action in (("validate", "Workflow B: validate the proposed configuration and recommendation", _validate),
                                    ("trial", "Workflow B: run an isolated trial with the shared engine", _trial)):
        step = commands.add_parser(name, help=help_text)
        step.add_argument("workspace")
        step.add_argument("--source-id", required=True)
        step.set_defaults(handler=_onboarding(action))

    register = commands.add_parser("register", help="Workflow B: record an explicit human approval or rejection")
    register.add_argument("workspace")
    register.add_argument("--source-id", required=True)
    register.add_argument("--decision", required=True, choices=("approve", "reject"))
    register.add_argument("--reviewer", required=True, help="name of the human reviewer making the decision")
    register.add_argument("--approve-fingerprint", help="SHA-256 of the exact configuration bytes the reviewer approves")
    register.add_argument("--clarification", action="append", default=[], help="human clarification (repeatable)")
    register.add_argument("--reason", help="reason for a rejection")
    register.set_defaults(handler=_onboarding(_register))

    args = parser.parse_args(argv)
    return args.handler(args)
