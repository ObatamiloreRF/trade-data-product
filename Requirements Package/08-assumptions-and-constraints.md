# Assumptions and Constraints

## Assumptions

| ID | Assumption | Impact | Owner | Validation | Status |
|---|---|---|---|---|---|
| ASM-1 | Source A and Source B provide comparable trade information that can be represented by the canonical trade attributes. | Enables mapping and consolidation. | Data Product Owner | Verify against supplied source schemas. | Proposed |
| ASM-2 | A canonical record represents one source trade record at its supplied granularity. | Determines output row granularity. | Data Product Owner | Confirm in assessment output. | Proposed |
| ASM-3 | Source trade identifiers may be source-local rather than globally unique. | Prevents assumptions of cross-source uniqueness. | Data Quality Lead | Human approval required. | Unapproved decision |
| ASM-4 | Identical trade identifiers in different source systems do not necessarily indicate duplicate trades. | Controls duplicate classification. | Data Quality Lead | Human approval required. | Unapproved decision |
| ASM-5 | Trade value may be quantity multiplied by price for approved accepted records. | Defines a derived calculation rule. | Business / Finance Reviewer | Approve formula, precision, and validity rules. | Unapproved decision |
| ASM-6 | Synthetic or assessment datasets are sufficient for the implementation and testing scope. | Avoids reliance on live production data. | Engineering Lead | Verify synthetic input traceability. | Proposed |
| ASM-7 | AI will support a bounded engineering activity rather than operate autonomously on trade data. | Keeps AI within assessment scope. | Engineering Lead | Validate selected AI activity. | Proposed |
| ASM-8 | Missing or invalid values are not to be invented or imputed without an approved deterministic rule. | Prevents unsupported data correction. | Data Quality Lead | Validate source and quality outputs. | Proposed |
| ASM-9 | Monetary aggregation across currencies is not valid without an approved foreign-exchange methodology and data. | Prevents misleading business aggregation. | Business / Finance Reviewer | Approve an aggregation rule. | Human-directed constraint |
| ASM-10 | Negative, zero, and fractional quantity or price values remain unresolved until policy is approved. | Affects validity and trade-value calculations. | Business / Finance Reviewer | Review representative scenarios. | Unapproved decision |

## Constraints

| ID | Constraint | Impact | Mitigation | Origin Classification | Status |
|---|---|---|---|---|---|
| CON-1 | The assessment is limited to a lightweight two-to-three-hour package scope. | Prevents production-scale design or infrastructure. | Keep requirements proportionate and defer implementation detail. | Explicit — assessment effort | Approved scope |
| CON-2 | The solution must remain within Package 1 — Requirements Analysis until explicit approval to progress. | Prevents premature design or implementation. | Complete and approve requirements before solution design. | Human-directed execution restriction | Approved scope |
| CON-3 | No synthetic datasets are to be created or modified during requirements analysis. | Prevents implementation preparation in this package. | Defer test-data preparation to implementation execution. | Human-directed execution restriction | Approved scope |
| CON-4 | No implementation technology or technical architecture is to be selected in this package. | Keeps requirements vendor and design neutral. | Record constraints and defer architecture decisions. | Human-directed execution restriction | Approved scope |
| CON-5 | No unapproved business rule may be treated as an established requirement. | Prevents unsupported assumptions becoming obligations. | Mark unresolved items as proposed or requiring approval. | Human-directed governance constraint | Approved scope |
| CON-6 | No live, sensitive, or production trade data may be used for the AI demonstration. | Limits operational and privacy risk. | Use synthetic or assessment data only. | Human-directed / assessment synthetic context | Proposed |
| CON-7 | Cross-source identifier collisions must not be treated as duplicate trades without approval. | Avoids incorrect record removal. | Track source provenance and separate identity findings. | Human-directed refinement | Proposed |
| CON-8 | Currency normalization and text cleansing require explicit approval. | Avoids changing business meaning. | Preserve source values unless an approved rule exists. | Human-directed refinement | Proposed |
| CON-9 | Financial precision and rounding are not defined by the assessment. | Prevents invented financial policy. | Defer precision design and quantify only under approved rules. | Human-directed ambiguity control | Unapproved decision |
| CON-10 | The exact exception-report format and reconciliation formula are deferred to Solution Design. | Avoids premature technical reporting decisions. | Record reconciliation outcomes as requirements only. | Human-directed review finding | Approved scope boundary |
