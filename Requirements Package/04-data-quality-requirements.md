# Data Quality Requirements

## Quality Dimensions

The product must support completeness, validity, uniqueness, consistency, financial precision, traceability, reconciliation, publication integrity and source compatibility checks.

## Data Quality Requirements Register

| ID | Dimension | Requirement | Origin Classification | Priority | Approval Status |
|---|---|---|---|---|---|
| DQR-1 | Completeness | Required canonical fields must be checked for missing or empty values. | Product requirement | High | Approved prototype |
| DQR-2 | Completeness | Missing mandatory source attributes must not be inferred, invented or imputed. Records with missing mandatory attributes must be quarantined and remain traceable. Approved derivation of `source_system` and `trade_value` is distinct from imputation. | Approved completeness and financial policy | High | Approved prototype |
| DQR-3 | Traceability | Missing-value findings must identify source, source-record position, affected field and original value. | Product requirement | High | Approved prototype |
| DQR-4 | Validity | Units must follow the approved numeric and boundary rules. | Approved financial policy | High | Approved prototype |
| DQR-5 | Validity | Price must follow the approved numeric and boundary rules. | Approved financial policy | High | Approved prototype |
| DQR-6 | Validity | Invalid numeric units or price values must be flagged and retained traceably. | Approved financial policy | High | Approved prototype |
| DQR-7 | Validity | NaN and infinite units or price values must not enter canonical publication. | Approved financial policy | High | Approved prototype |
| DQR-8 | Currency | Currency formatting and supported values must follow the documented approved prototype reference. | Approved currency policy | High | Approved prototype |
| DQR-9 | Consistency | Canonical records must remain consistent with approved mappings and source meanings. | Product requirement | High | Approved prototype |
| DQR-10 | Financial Consistency | Trade value must equal units multiplied by price under the approved validity and precision rules. | Approved financial policy | High | Approved prototype |
| DQR-11 | Identifier Integrity | Source identifiers must preserve capitalization and meaning unless an approved rule changes them. | Approved standardization policy | High | Approved prototype |
| DQR-12 | Correction | Corrections may use only approved deterministic rules. | Governance requirement | High | Approved prototype |
| DQR-13 | Traceability | Corrections must preserve original values and correction findings. | Governance requirement | High | Approved prototype |
| DQR-14 | Disposition | Missing, invalid, conflicting or unsupported records must be quarantined. An otherwise valid redundant copy may be excluded only outside an unresolved source-local identifier conflict. | Approved disposition policy | High | Approved prototype |
| DQR-15 | Uniqueness | Exact duplicates and conflicting source-local records must be distinguished. | Approved identity policy | High | Approved prototype |
| DQR-16 | Uniqueness | For valid equivalent records with no unresolved source-local identifier conflict, retain one valid representative and traceably exclude redundant copies. Invalid records must not be excluded as valid duplicates, and failed conversions must not establish duplicate equivalence. | Approved duplicate policy | High | Approved prototype |
| DQR-17 | Uniqueness | All reliably identifiable members of a source-local identifier group must participate in conflict evaluation, including invalid members. If equivalence cannot be reliably established, every member of the unresolved repeated identifier group must be quarantined. No arbitrary selection or averaging is permitted. | Approved conflict policy | High | Approved prototype |
| DQR-18 | Uniqueness | Identical identifiers across sources must remain separate source records unless an authoritative economic matching rule is approved. | Approved identity policy | High | Approved prototype |
| DQR-19 | Composite Identity | `(source_system, trade_id)` is the source-level canonical uniqueness key and not global economic uniqueness. | Approved identity policy | High | Approved prototype |
| DQR-20 | Traceability | Rejected, quarantined or excluded records must remain identifiable through findings or exception records. | Product requirement | High | Approved prototype |
| DQR-21 | Traceability | Findings must identify source, source-record position, rule, field and reason where available. | Product requirement | High | Approved prototype |
| DQR-22 | Traceability | Findings must remain separate from final dispositions. | Product requirement | High | Approved prototype |
| DQR-23 | Traceability | Approved corrections must remain linked to original values and correction findings. | Product requirement | High | Approved prototype |
| DQR-24 | Reconciliation | Every input record must have exactly one final disposition in a successfully completed run. | Approved reconciliation policy | High | Approved prototype |
| DQR-25 | Reconciliation | For a successful run, published plus quarantined plus excluded records must equal total input records. | Approved reconciliation policy | High | Approved prototype |
| DQR-26 | Reconciliation | Finding counts may overlap and must not replace source-record disposition reconciliation. | Product requirement | High | Approved prototype |
| DQR-27 | Reconciliation | Processing must not create unexplained record loss or duplication. | Product requirement | High | Approved prototype |
| DQR-28 | Semantic Compatibility | A future source mapping must demonstrate semantic compatibility rather than rely on field-name similarity alone. | Approved new-source policy | High | Approved prototype |
| DQR-29 | Structural Compatibility | Missing required columns or renamed required columns must block or trigger investigation for the affected source rather than silently produce canonical records. | Approved structural-change policy | High | Approved prototype |
| DQR-30 | Identifier Completeness | Missing trade identifiers must be quarantined and must not be invented or imputed. | Approved financial and traceability policy | High | Approved prototype |
| DQR-31 | Financial Precision | Duplicate equivalence and trade-value calculation must occur only after precision-preserving ingestion and transformation. | Approved financial policy | High | Approved prototype |
| DQR-32 | Currency Integrity | Missing or unsupported currencies must be quarantined and must not be inferred or replaced. | Approved currency policy | High | Approved prototype |
| DQR-33 | Snapshot Integrity | Reconciliation must verify source-row accountability, canonical accuracy, financial calculations and consumption integrity before snapshot publication. | Approved snapshot policy | High | Approved prototype |
