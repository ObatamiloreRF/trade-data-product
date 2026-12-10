# Trade Data Product

## Business Problem

A Global Markets business receives trade information from multiple systems whose fields and representations differ. This inconsistency makes trade data harder to validate, consolidate and consume safely.

The Trade Data Product provides a reusable local engineering solution that:

- Ingests multiple trade sources.
- Maps source fields into a canonical Trade model.
- Applies deterministic cleansing and data-quality controls.
- Calculates and publishes standardized trade records.
- Accounts for rejected, quarantined and excluded records.
- Provides a currency-safe business consumption example.
- Demonstrates responsible AI-assisted source onboarding.

## Product Capabilities

- Canonical fields: `trade_id`, `source_system`, `book`, `instrument`, `quantity`, `price`, `currency`, and `trade_value`.
- Source lineage and source-system provenance.
- Configuration-driven source-to-target mappings.
- Decimal-safe quantity, price and trade-value processing.
- Completeness, validity, uniqueness and reconciliation controls.
- Published, Quarantined and Excluded record dispositions.
- A primary consumption output for traded value by book and currency.
- AI-assisted source mapping with human approval and runtime separation.

## Architecture

```mermaid
flowchart LR
    A[Source A CSV] --> I[Source Adapters]
    B[Source B CSV] --> I
    I --> M[Approved Mapping Configuration]
    M --> T[Transformation]
    T --> Q[Data Quality]
    Q --> D[Record Disposition]
    D --> P[Published Trades]
    D --> X[Quarantined Records]
    D --> E[Excluded Duplicates]
    P --> C[Reconciliation]
    X --> C
    E --> C
    P --> U[Business Consumption]
```

## Setup and Execution

### Requirements

- Python 3.11 or newer
- `pytest` for tests

### Setup

From the repository root:

```text
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
```

For the currently configured environment, the executable Python can also be selected directly by the workspace.

### Run

```text
python -m trade_data_product
```

The command reads:

- `fixtures/baseline/source_a.csv`
- `fixtures/baseline/source_b.csv`
- `config/approved/mappings.json`

It writes canonical, consumption, quality, reconciliation and disposition artifacts under `output/`.

### Tests

```text
python -m pytest tests -q
```

## Data Processing Workflow

1. Read source files and assign source provenance.
2. Apply approved source-to-target mappings.
3. Normalize approved text and currency fields.
4. Convert numeric fields using exact decimal arithmetic.
5. Apply completeness, validity and consistency checks.
6. Evaluate identifier and duplicate behavior.
7. Assign a final Published, Quarantined or Excluded disposition.
8. Reconcile all input records.
9. Publish canonical trade output and the consumption example.

## AI Engineering Capability

AI assists source onboarding by proposing source-to-target mappings and identifying uncertain mappings. The proposal workflow is separate from the deterministic trade-processing pipeline.

Human reviewers approve, reject or modify proposals. Only approved configuration enters runtime execution.

The proposed mapping file is preserved in `config/proposed/`, and the approved runtime configuration is preserved in `config/approved/mappings.json`. The AI tool itself has not yet been selected or exercised, so no fabricated AI output or productivity improvement is claimed.

## Quality Engineering

Quality checks cover mapping, missing values, invalid numeric values, currency formats, duplicate identifiers, conflicting records, reconciliation, trade-value calculations and currency-safe aggregation.

Implemented tests cover source adapters, mapping validation, proposal separation, Decimal conversion, currency normalization, duplicate behavior, reconciliation, publication and baseline/extended pipeline integration.

## Quality Evidence

At Milestone 5 implementation validation:

- Complete pytest suite: `28 passed`
- Workspace/Pylance diagnostics: no errors found
- Baseline input records: `4`
- Published records: `4`
- Quarantined records: `0`
- Excluded records: `0`
- Reconciliation: successful with no unaccounted records

Baseline currency-safe consumption:

- `EQ_US / USD`: 3 trades, traded value `147550.00`
- `EQ_UK / GBP`: 1 trade, traded value `375.00`

These results are implementation execution evidence, not a claim of final product acceptance.

## Assumptions and Limitations

- The proof-of-concept uses local CSV inputs and approved configurations.
- The composite identity is `source_system + trade_id`.
- Cross-source identifier collisions do not trigger duplicate removal.
- Missing values are not imputed or inferred without an approved rule.
- Monetary values are not aggregated across currencies without approved FX data and methodology.
- The implementation is not a production trading or market-risk system.
- Unresolved financial policies must be approved before expected outcomes are finalized.

## Future Enhancements

- Relational or scalable trade storage
- Production ingestion interfaces
- Centralized mapping and data-quality configuration
- Enterprise currency reference management
- Approved FX conversion services
- Monitoring and operational alerting
- Broader source-onboarding automation

## Documentation

- `Requirements Package/` — approved product requirements
- `Solution Design/` — product architecture and design decisions
- Source-to-target mapping documentation
- Implementation and quality evidence to be added during later approved packages