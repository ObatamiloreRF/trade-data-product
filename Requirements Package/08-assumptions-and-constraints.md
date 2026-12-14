# Assumptions and Constraints

## Approved Prototype Assumptions

| ID | Assumption | Impact | Status |
|---|---|---|---|
| ASM-1 | Source A and Source B provide comparable trade information that can be represented by the canonical model. | Supports the two approved mappings. | Approved prototype |
| ASM-2 | A canonical record represents one accepted source trade row. | Determines canonical publication granularity. | Approved prototype |
| ASM-3 | Source trade identifiers are source-local unless an authoritative economic-matching rule is approved. | Prevents cross-source deduplication. | Approved prototype |
| ASM-4 | Identifiers repeated within a source require exact-equivalence or conflict evaluation before disposition. | Controls duplicate handling. | Approved prototype |
| ASM-5 | Trade value is units multiplied by price for valid published records. | Defines the approved derived financial value. | Approved prototype |
| ASM-6 | Missing or invalid values are not invented or imputed. | Prevents unsupported correction. | Approved prototype |
| ASM-7 | AI supports bounded source-onboarding engineering and does not operate autonomously on trade publication. | Keeps AI within human-governed scope. | Approved prototype |
| ASM-8 | Monetary aggregation across currencies is not permitted without approved FX methodology. | Prevents misleading aggregation. | Approved prototype |
| ASM-9 | Negative units represent signed trading activity for this equity-oriented prototype. | Defines units validity and signed traded value. | Approved prototype |
| ASM-10 | Zero units are invalid; negative and zero prices are invalid. | Defines quarantine outcomes. | Approved prototype |
| ASM-11 | The initial supported currency reference is USD, CAD, GBP and EUR. | Defines prototype currency scope. | Approved prototype |
| ASM-12 | Full-snapshot processing represents current successfully processed source collections. | Determines publication behavior. | Approved prototype |

## Product Constraints

| ID | Constraint | Impact | Mitigation | Status |
|---|---|---|---|---|
| CON-6 | No live, sensitive or production trade data may be used for AI-assisted source onboarding. | Limits operational and privacy risk. | Use synthetic or authorized test data only. | Approved prototype |
| CON-7 | Cross-source identifier collisions must not be treated as duplicate trades without approval. | Avoids incorrect record removal. | Preserve source provenance and separate identifier findings. | Approved prototype |
| CON-8 | Currency normalization and text cleansing require explicit approved rules. | Avoids changing business meaning. | Preserve original values and corrections. | Approved prototype |
| CON-9 | Financial precision and rounding are governed by approved outcomes, not a universal Global Markets rule. | Prevents unsupported financial policy. | Preserve precision and defer implementation mechanics to Solution Design. | Approved prototype |
| CON-12 | Automated scheduling, streaming, real-time processing and live AI are not required. | Keeps the product lightweight and proportionate. | Support executed batch-style snapshots and deterministic recurring processing. | Approved prototype |
| CON-13 | Historical accumulation, incremental append, incremental upsert and correction versioning are outside scope. | Prevents unsupported publication behavior. | Use full snapshot replacement only after successful execution. | Approved prototype |
| CON-14 | A failed required source or pipeline execution must not replace a successful published snapshot. | Protects publication integrity. | Report failure and retain or delay replacement. | Approved prototype |
