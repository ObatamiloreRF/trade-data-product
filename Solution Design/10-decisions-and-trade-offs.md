# Decisions and Trade-offs

## Scope

Maintain an explicit decision log for approved decisions, proposed design choices and unresolved human approval dependencies.

## Decision Log

| Decision ID | Topic | Approved or Proposed Decision | Rationale | Status |
|---|---|---|---|---|
| SD-001 | Implementation technology | Python, CSV, Python `Decimal`, pytest | Lightweight, reproducible and proportionate | Approved at this design stage |
| SD-002 | Canonical uniqueness key | `(source_system, trade_id)` | Avoids assumption of global trade identifiers | Approved direction |
| SD-003 | Exact duplicates | Retain one record; exclude additional exact copies with traceability | Prevents duplicate volume and trace loss | Approved |
| SD-004 | Conflicting duplicate group | Quarantine the entire conflicting group | Avoid arbitrary record selection | Approved |
| SD-005 | Cross-source collisions | Retain both valid source records | Identifiers are source-local | Approved |
| SD-006 | Missing identifier | Quarantine; do not generate replacement | Avoid invented identifiers | Approved |
| SD-007 | Identifier whitespace | Trim and log correction | Enables consistent composite-key evaluation | Approved |
| SD-008 | Identifier casing | Preserve original case; no case-insensitive semantics | Avoid unauthorized identifier alteration | Approved |
| SD-009 | Missing source values | Do not impute or invent values | Preserves source integrity | Approved |
| SD-010 | Currency normalization | Trim whitespace and uppercase | Deterministic normalization | Approved |
| SD-011 | Currency symbols | Do not infer currency from symbols | Prevent ambiguous conversion | Approved |
| SD-012 | Baseline fixtures | Preserve provided baseline records unchanged | Establishes independent baseline | Approved |
| SD-013 | Synthetic fixtures | Generate 15–20 records per source in Package 4 | Provides representative testing coverage | Approved |
| SD-014 | Extended fixture manifest | Independently records scenarios and expected outcomes | Prevents pipeline behavior from determining test expectations | Approved |
| SD-015 | Record dispositions | Published, Quarantined and Excluded | Creates mutually exclusive reconciliation categories | Proposed; confirm consolidated design |
| SD-016 | Trade value | `quantity * price` with Decimal | Derived canonical calculation | Proposed; requires formula policy approval |
| SD-017 | Negative quantities | May represent signed activity | Equity-focused proposed assumption | Requires confirmation |
| SD-018 | Zero quantity | Proposed invalid | Avoid meaningless or invalid traded quantity | Requires confirmation |
| SD-019 | Fractional quantity | Proposed permitted | Supports realistic equity and analytical cases | Requires confirmation |
| SD-020 | Negative price | Proposed invalid | Equity-focused proposed assumption | Requires confirmation |
| SD-021 | Zero price | Proposed invalid | Avoid division or value ambiguity in scope | Requires confirmation |
| SD-022 | Fractional price | Proposed permitted | Supports realistic decimal prices | Requires confirmation |
| SD-023 | Financial precision | Decimal arithmetic; no premature rounding | Prevents binary floating-point distortion | Precision and rounding require confirmation |
| SD-024 | Primary consumption | Traded value by book and currency with trade count | Currency-safe and reusable | Proposed; confirm aggregation naming |
| SD-025 | Cross-currency aggregation | Not performed without approved FX methodology | Prevents misleading monetized totals | Approved |
| SD-026 | AI capability | AI-assisted source mapping and onboarding | Reduces repetitive mapping analysis and surfaces semantic ambiguity for human review | Proposed; tool and evidence method remain to select |
| SD-027 | AI runtime | No live LLM dependency | Deterministic operational processing | Proposed; confirm as design direction |
| SD-028 | Currency validation reference | Locally available versioned supported-currency list or ISO reference | Enables deterministic validation | Proposed; Package 3 implementation choice |

## Duplicate and Identifier Decisions

- Composite uniqueness is source-aware.
- Identifier case remains significant.
- Duplicate evaluation occurs after approved normalization.
- Conflicting groups are quarantined, not merged.
- Exact duplicates are excluded with traceability.

## Cleansing Decisions

- Identifier whitespace is corrected and traced.
- Currency whitespace and uppercase normalization are approved.
- Missing values are not imputed.
- Book and instrument values are preserved unless separately approved.

## Financial and Precision Decisions

The formula is proposed as quantity multiplied by price. Precision, rounding and serialization remain unresolved. Negative and zero quantity/price outcomes require explicit confirmation.

## Currency Decisions

- Normalize trim and uppercase.
- Validate through documented reference.
- Do not infer from symbols.
- Do not perform FX conversion.

## Reconciliation Decisions

- Every input has exactly one disposition.
- Quality findings remain separate from disposition counts.
- The reconciliation formula is fixed as the proposed design.
- Exact reporting fields remain implementation-detail decisions.

## AI Governance Decisions

- AI output is a proposal.
- Human authority approves, rejects or modifies.
- Runtime loads approved configuration only.
- No live AI is required for pipeline execution.
- Improvement evidence must be actual and measurable or observable.

## Deferred Decisions

- Final quantity and price validity outcomes
- Precision and rounding scale
- Currency reference implementation
- Exception report physical format
- AI tool and productivity evidence method
- Package 3 implementation detail
