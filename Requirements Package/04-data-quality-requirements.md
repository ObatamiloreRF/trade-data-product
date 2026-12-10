# Data Quality Requirements

## Quality Dimensions

The product must support completeness, validity, uniqueness, consistency, traceability and reconciliation checks for supported source datasets.

## Data Quality Requirements Register

| ID | Dimension | Requirement | Origin Classification | Priority | Approval Status |
|---|---|---|---|---|---|
| DQR-1 | Completeness | Required canonical fields must be checked for null or empty values. | Product requirement | High | Proposed |
| DQR-2 | Completeness | Missing values must not be inferred or imputed without an approved rule. | Human-directed control | High | Proposed |
| DQR-3 | Traceability | Missing-value findings must identify the source record and affected field. | Product requirement | High | Proposed |
| DQR-4 | Validity | Quantity must follow approved numeric and boundary rules. | Product requirement | High | Requires human approval |
| DQR-5 | Validity | Price must follow approved numeric and boundary rules. | Product requirement | High | Requires human approval |
| DQR-6 | Validity | Invalid numeric types must be flagged and retained traceably. | Product requirement | High | Proposed |
| DQR-7 | Validity | Non-finite numeric values must not be processed as valid numbers. | Product requirement | Medium | Proposed |
| DQR-8 | Currency | Currency formatting and supported values require approved rules. | Product requirement | Medium | Requires human approval |
| DQR-9 | Consistency | Canonical records must remain consistent with approved mappings. | Product requirement | High | Proposed |
| DQR-10 | Financial Consistency | Trade value must follow the approved quantity-times-price rule. | Derived product requirement | High | Requires human approval |
| DQR-11 | Identifier Integrity | Source identifiers must not be reformatted into different meanings without approval. | Human-directed control | High | Proposed |
| DQR-12 | Correction | Corrections may use only approved deterministic rules. | Governance requirement | High | Requires human approval |
| DQR-13 | Traceability | Corrections must preserve original values and correction findings. | Governance requirement | High | Requires human approval |
| DQR-14 | Disposition | Every invalid or incomplete record must receive an approved final disposition. | Product requirement | High | Requires human approval |
| DQR-15 | Uniqueness | Exact duplicates and conflicting source-local records must be distinguished. | Product requirement | High | Proposed |
| DQR-16 | Uniqueness | Exact duplicates within a source may be excluded with traceability. | Approved human decision | High | Approved |
| DQR-17 | Uniqueness | Conflicting records sharing an identifier must be quarantined without arbitrary selection. | Approved human decision | High | Approved |
| DQR-18 | Uniqueness | Identical identifiers across sources remain separate source records. | Approved human decision | High | Approved |
| DQR-19 | Composite Identity | `(source_system, trade_id)` is the proposed canonical uniqueness key. | Human-approved design direction | Medium | Proposed |
| DQR-20 | Traceability | Rejected or excluded records must remain identifiable through findings or exception records. | Product requirement | High | Proposed |
| DQR-21 | Traceability | Findings must identify source, row, rule, field and reason where available. | Product requirement | High | Proposed |
| DQR-22 | Traceability | Findings must remain separate from final dispositions. | Product requirement | High | Proposed |
| DQR-23 | Traceability | Corrected records must remain linked to original values and corrections. | Product requirement | High | Proposed |
| DQR-24 | Reconciliation | Every input record must have exactly one final disposition or explicit processing error. | Product requirement | High | Proposed |
| DQR-25 | Reconciliation | Final disposition counts must reconcile to total input records. | Product requirement | High | Proposed |
| DQR-26 | Reconciliation | Finding counts may overlap and must not replace disposition reconciliation. | Product requirement | Medium | Proposed |
| DQR-27 | Reconciliation | Processing must not create unexplained record loss or duplication. | Product requirement | High | Proposed |
