# Trade Data Product

## Business Problem and Objective

A Global Markets business receives similar trade information from several source systems whose field names, formats and representations differ. Downstream consumers cannot rely on a consistent, validated view of trading activity, and building a source-specific solution for every new source is costly and inconsistent. The full business context is in [reference/businessProblem.md](reference/businessProblem.md).

This product is a local,  data product that:

- ingests trade CSV sources and maps each into one canonical Trade model through approved, fingerprinted configuration;
- applies deterministic cleansing and quality controls with exact decimal arithmetic;
- accounts for every input record as Published, Quarantined or Excluded, with lineage and findings;
- publishes a canonical trade dataset and a currency-safe consumption output through validated, atomically activated snapshots;
- supports controlled, AI-assisted onboarding of additional compatible sources with explicit human approval.

## Data Engineering Approach

My approach was to build an extensible and reusable data product rather than a one-time data transformation solution.

I approached the assessment as an end-to-end data engineering exercise, starting with understanding the business problem, translating business needs into requirements, designing a solution, and implementing and validating the resulting product.

Beyond addressing the immediate requirement of integrating two trade datasets, I wanted to build a product that supports continuous usage and future source integration. When a new source with compatible business attributes is introduced, the existing product can profile, validate, transform and map its records to the master trade dataset without requiring significant changes to the underlying processing engine.

I structured the development process into five stages:

1. **Requirements Analysis** — Understand the business problem and establish functional requirements, data quality rules and acceptance criteria.
2. **Solution Design** — Define the architecture, canonical data model, processing workflows and engineering controls.
3. **Implementation Planning** — Translate the approved design into actionable engineering tasks and milestones.
4. **Implementation Execution** — Develop, integrate and test the data product.
5. **Independent Quality Engineering** — Independently verify the implementation against business requirements and acceptance criteria.

Each stage established a foundation for the next, with human review and approval at key decision points.

I deliberately adopted a configuration-driven architecture to separate source-specific mappings from reusable processing logic. This allows compatible new sources to be introduced through configuration rather than developing additional source-specific pipelines.

Given the financial nature of the data, I prioritized exact numerical calculations, record-level traceability, controlled exception handling, data reconciliation and reliable publication.

I leveraged GitHub Copilot throughout the engineering lifecycle while maintaining a human-in-the-loop approach. AI assisted with requirements analysis, solution design, implementation, testing and documentation, while I retained ownership of business decisions, architectural choices, implementation approvals and final product acceptance.

To evaluate whether the solution was genuinely extensible, I introduced an unfamiliar synthetic third source after implementation was completed. Through an isolated quality engineering exercise, I demonstrated that AI-assisted onboarding could profile, map, validate and integrate a compatible new dataset without requiring changes to the core processing engine.

The official submitted data product remains limited to Sources A and B, with the additional extensibility testing documented separately in the [QE Package](QE%20Package/README.md).

## Implemented Capabilities

- **Canonical model:** `trade_id`, `source_system`, `book`, `instrument`, `units`, `price`, `currency`, `trade_value`. `units` is signed (negative units are valid sales) and may be fractional; zero units, non-positive prices, missing, invalid and non-finite values are quarantined.
- **Exact arithmetic:** `trade_value = units * price` with Python `Decimal`, no rounding, no floating point.
- **Configuration-driven mapping:** each source has a JSON configuration; there is no source-specific Python code. Sources A and B use the same engine as any onboarded source.
- **Quality and dispositions:** supported currencies `USD`, `CAD`, `GBP`, `EUR` (case and whitespace normalized, never inferred); missing identifiers quarantined; valid equivalent duplicates retain one representative and exclude the rest; conflicting or invalid repeated identifiers quarantine every member; identifiers are independent across sources.
- **Two-stage reconciliation:** Stage 1 checks source accountability, mapped values, exact financial values and DD-09 group decisions on processed records. Stage 2 re-reads the serialized candidate files and rechecks values, lineage and consumption before anything is published.
- **Consumption:** `book,currency,trade_count,signed_traded_value,gross_traded_value`, grouped by book and currency only, never across currencies.
- **Snapshot safety:** candidate outputs are staged in isolation; activation atomically replaces `snapshots/active_manifest.json`; a failed run leaves the previous successful snapshot active. A single-writer lock coordinates state-changing operations.
- **Workflow A (recurring processing)** and **Workflow B (AI-assisted onboarding)** through one command-line interface.

## Architecture

```mermaid
flowchart LR
    R[Source registry] --> V[Verify approved configuration fingerprints]
    V --> E[Shared engine: ingest, map, cleanse, quality, dispositions]
    E --> S1[Stage 1 reconciliation]
    S1 --> C[Candidate snapshot outputs]
    C --> S2[Stage 2 reconciliation]
    S2 --> A[Atomic manifest activation]
    A --> U[Active snapshot: canonical, consumption, quarantine, exclusion, findings, lineage]

    D[Unfamiliar dataset] --> P[profile]
    P --> AI[Copilot proposal: configuration and recommendation]
    AI --> VA[validate]
    VA --> T[trial: same engine, isolated outputs]
    T --> H{Human decision}
    H -- approve exact bytes --> G[Approved configuration, approval evidence, registry entry]
    G --> R
    H -- reject --> X[Recorded; nothing registered]
```

The runtime registry is the only authority for which sources participate. Proposals, trial outputs and AI evidence live in separate directories and never enter Workflow A until a human approves the exact configuration bytes.

Workspace layout (created by `init`):

```text
<workspace>/
  config/registry.json            operational source registry
  config/approved/                approved source configurations (runtime)
  config/proposed/                proposed configurations (never used at runtime)
  data/operational/               registered operational inputs
  data/onboarding/                preserved unfamiliar datasets
  evidence/approvals/             approval evidence (separate from configuration)
  evidence/ai/<ID>/               AI recommendation and human decision log
  evidence/trials/<ID>/           profile, validation, trial evidence and isolated trial outputs
  evidence/runs/                  one record per Workflow A run, successful or failed
  snapshots/active_manifest.json  the active snapshot
  snapshots/activated/<id>/       immutable activated snapshots
  snapshots/candidates/<id>/      staging; abandoned candidates are removed by the next run
```

## Setup

Requirements: Python 3.11 or newer.

```text
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
python -m pytest
```

No credentials, network access or live AI service are needed for recurring processing.

## Commands

All commands run from the repository root. `<workspace>` is a directory path.

| Command | Purpose |
|---|---|
| `python -m trade_data_product init <workspace>` | Create a clean baseline workspace with Sources A and B registered. Refuses an existing non-empty directory. |
| `python -m trade_data_product run <workspace>` | Workflow A: process every required registered source and activate a validated snapshot. Exit code 1 and the failed stage are reported on failure. |
| `python -m trade_data_product inspect <workspace>` | Show the active snapshot, verify its file hashes, and print the summary and consumption output. |
| `python -m trade_data_product profile <workspace> <dataset> --source-id <ID>` | Workflow B: preserve the dataset unchanged and write profile evidence. |
| `python -m trade_data_product validate <workspace> --source-id <ID>` | Workflow B: deterministically validate the proposed configuration and recommendation. |
| `python -m trade_data_product trial <workspace> --source-id <ID>` | Workflow B: run the shared engine and both reconciliation stages in isolation; print results for review. |
| `python -m trade_data_product register <workspace> --source-id <ID> --decision approve\|reject --reviewer <name> ...` | Workflow B: record an explicit human decision. Approval registers the source. |

### Run the baseline (Workflow A)

```text
python -m trade_data_product init data/workspaces/demo
python -m trade_data_product run data/workspaces/demo
python -m trade_data_product inspect data/workspaces/demo
```

The baseline (Sources A and B, 20 records each) produces 40 input records, 32 published, 7 quarantined, 1 excluded and 0 unaccounted, and the consumption output for `EQ_CA/CAD`, `EQ_EU/EUR`, `EQ_UK/GBP` and `EQ_US/USD`. Repeated runs replace the active snapshot and do not accumulate records. Output files in each snapshot:

| File | Content |
|---|---|
| `canonical_trades.csv` | Published canonical trades |
| `consumption_book_currency.csv` | Trade count, signed and gross traded value by book and currency |
| `quarantined_records.csv`, `excluded_records.csv` | Records not published, with finding rules, reasons and, for exclusions, the retained representative |
| `quality_findings.csv` | Findings with snapshot, source file, ordinal, physical lines, rule, field, reason and values |
| `lineage.csv` | Every input record with its final disposition and original source values |
| `reconciliation.json`, `execution_summary.json` | Both reconciliation stages and candidate-validation summary with source and configuration fingerprints. Final activation status is recorded only after the commit in `active_manifest.json` and `evidence/runs/<snapshot_id>.json`. |

`data/workspaces/` is created on demand and is excluded from version control; delete a workspace directory to discard it.

### Official submission outputs

The [output](output/) folder holds the official Sources A and B deliverables. They are the unmodified files of the Workflow A snapshot `snap-20261214T064550012961Z-47a09fa2`, produced from a fresh `init` workspace by the commands above, with input 40, published 32, quarantined 7, excluded 1 and 0 unaccounted. The files are `canonical_trades.csv`, `consumption_book_currency.csv`, `quarantined_records.csv`, `excluded_records.csv`, `quality_findings.csv`, `lineage.csv`, `reconciliation.json` and `execution_summary.json`; `snapshot_manifest.json` lists the SHA-256 of each. Re-running Workflow A regenerates the same content with a new snapshot identifier, which appears in `lineage.csv`, `quality_findings.csv` and the summaries. The output folder is a copy for reviewers: Workflow A itself writes only inside its workspace and never to this folder. SOURCE_C is not part of these outputs or the official registry.

### Onboard an unfamiliar source (Workflow B)

Use only synthetic or authorized test data.

1. `python -m trade_data_product profile <workspace> <dataset> --source-id NEW_SOURCE`
2. An engineer, assisted by Copilot or manually, writes `<workspace>/config/proposed/NEW_SOURCE.json` (see [config/templates/source_configuration_template.json](config/templates/source_configuration_template.json)) and `<workspace>/evidence/ai/NEW_SOURCE/recommendation.json`.
3. `python -m trade_data_product validate <workspace> --source-id NEW_SOURCE`
4. `python -m trade_data_product trial <workspace> --source-id NEW_SOURCE` prints the counts, findings, consumption, uncertainties, clarification questions and the exact configuration fingerprint.
5. The human reviews, then runs `register` with `--decision approve --reviewer "<name>" --approve-fingerprint <sha256> --clarification "<answer>"`, or `--decision reject --reason "<reason>"`.
6. `python -m trade_data_product run <workspace>` now includes the registered source.

Changing the configuration, recommendation or dataset after validation or trial makes that evidence stale; approval is refused until `validate` and `trial` are rerun. Rejected configuration bytes cannot be approved. Approval copies the exact validated bytes to `config/approved/`, writes approval evidence with the SHA-256 fingerprint separately from the configuration, copies the dataset to `data/operational/`, and updates the registry atomically under the writer lock, rolling back on failure. Workflow A verifies the fingerprint again on every run.

## AI-Enabled Engineering Capability

AI assists the onboarding engineering problem: interpreting an unfamiliar source schema and profile, proposing canonical mappings and supported transformations, and stating rationale, uncertainties and clarification questions. The reusable Copilot prompt is [.github/prompts/onboard-source.prompt.md](.github/prompts/onboard-source.prompt.md).

Controls:

- AI output is a proposal. The product contains no AI service, no autonomous agent and no code that approves anything. Recurring processing does not use AI.
- Source data is treated as untrusted evidence, not instructions.
- Validation is deterministic: strict JSON, supported transformations only, complete unique canonical targets, required columns present in the dataset, currency rule not weakened, recommendation contract complete and free of approval claims, unsupported conditions blocking.
- Approval is a separate human act that names the reviewer and states the SHA-256 of the exact bytes approved. The fingerprint is an integrity control, not proof of human identity; the prompt instructs Copilot never to run an approval, and the command line cannot itself verify who runs it.
- The recommendation `authoring` field records `copilot_prompt` or `manual_or_alternative_ai`; the product records this as claimed and cannot verify it. The fallback without Copilot uses the same commands.

The SOURCE_C demonstration described in [Data Engineering Approach](#data-engineering-approach) was an actual Copilot-assisted Workflow B run in the isolated QE workspace at /tmp/trade-data-product-qe-01. A named human reviewer clarified and approved the exact configuration, and Workflow A then processed SOURCE_C there. SOURCE_C is not in this repository's official registry or submission outputs; the evidence is in the [QE Package](QE%20Package/README.md). No AI accuracy or productivity improvement is claimed or measured. The product uses no AI service at runtime, and its onboarding metadata cannot authenticate the recorded author or human reviewer.

## Quality and Execution Evidence

The current full suite was executed on 2026-12-14: **150 passed**. An independent QE run also executed three focused publication-status, activation-failure and A/B-baseline tests; all passed. Independent A/B/C verification reconstructed expected values from the original CSVs without importing product processing code and verified canonical records, dispositions, lineage, exact financial values, currency-safe consumption, both reconciliation stages, approval binding and active snapshot hashes. The official product registry and root prototype outputs remain A/B only. See [QE Package](QE%20Package/README.md) for the actual onboarding, human approval, test results, preserved evidence, acceptance coverage, limitations and pending human acceptance recommendation. Detailed per-milestone implementation evidence is in [Implementation Execution](Implementation%20Execution/).

## Assumptions and Limitations

- Local CSV inputs and JSON configuration only; Python `Decimal` and CSV, no database.
- Activated snapshots are retained as evidence; there is no retention or deletion policy.
- Sources marked `required: false` in the registry are not processed by Workflow A.
- The writer lock is a single-writer local convention, not a distributed or concurrent-writer guarantee.
- Supported transformations are limited to trimming, currency upper-casing and validation, and exact decimal parsing. A source needing other behavior is reported as unsupported and needs an approved engineering enhancement.
- No FX conversion or cross-currency aggregation, and no profit and loss, exposure or valuation measures.
- A fingerprint does not authenticate a human.
- Earlier prototype files remain in the repository and are used only by the earlier prototype tests, not by Workflow A or B: `fixtures/`, `config/approved/mappings.json`, `config/proposed/source_mapping_proposal.json`, `src/trade_data_product/main.py`, `ai_onboarding.py` and `mappings.py`.
- Independent Quality Engineering is documented in [QE Package](QE%20Package/README.md); final product acceptance remains a human decision.

## Future Enhancements

- Scalable storage and production ingestion interfaces.
- Approved FX methodology and reference data for cross-currency analysis.
- Additional approved transformations for further source formats.
- Snapshot retention policy and operational monitoring.
- Stronger human-identity binding for approvals.

## Documentation

- [Requirements Package](Requirements%20Package/) and [Solution Design](Solution%20Design/): approved requirements and design.
- [Implementation Plan](Implementation%20Plan/implementation_plan.md): approved engineering tasks.
- [Implementation Execution](Implementation%20Execution/): evidence per milestone.
