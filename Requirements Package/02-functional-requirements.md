# Functional Requirements

## Scope

The product must ingest supported trade sources, map them into a canonical trade structure, handle source records, publish standardized output and provide reusable consumption.

## Functional Requirements Register

| ID | Category | Requirement | Origin Classification | Priority | Approval Status |
|---|---|---|---|---|---|
| FR-1 | Ingestion | The product must read supported Source A trade data. | Product requirement | High | Proposed |
| FR-2 | Ingestion | The product must read supported Source B trade data. | Product requirement | High | Proposed |
| FR-3 | Mapping | The product must support Source A trade fields for identifier, book, instrument, quantity, price and currency. | Product requirement | High | Proposed |
| FR-4 | Mapping | The product must support Source B trade fields for identifier, portfolio, security, units, trade price and currency. | Product requirement | High | Proposed |
| FR-5 | Canonical Mapping | The product must map both source schemas into the canonical Trade attributes. | Product requirement | High | Proposed |
| FR-6 | Standardization | Canonical field names and approved text normalization must not change source business meaning. | Product requirement | High | Proposed |
| FR-7 | Transformation | Quantity and price values must be converted to approved numeric representations. | Product requirement | High | Proposed |
| FR-8 | Standardization | Currency normalization must use a documented, approved deterministic rule. | Product requirement | Medium | Requires human approval |
| FR-9 | Provenance | The product must preserve the originating source system on every consolidated trade. | Product requirement | High | Proposed |
| FR-10 | Calculation | The product must calculate trade value from valid quantity and price values after the financial rule is approved. | Derived product requirement | High | Requires human approval |
| FR-11 | Quality Handling | The product must distinguish valid records, approved corrections, quarantine outcomes and excluded records. | Product requirement | High | Requires human approval |
| FR-12 | Uniqueness | The product must evaluate duplicates using source-local composite identity and distinguish exact duplicates, conflicting groups and cross-source collisions. | Product requirement | High | Proposed |
| FR-13 | Publication | The product must publish a consolidated standardized Trade dataset. | Product requirement | High | Proposed |
| FR-14 | Traceability | Rejected or excluded records must remain identifiable through a quality finding or exception record. | Product requirement | High | Proposed |
| FR-15 | Reconciliation | Every input record must be accounted for through reconciled final dispositions while quality findings remain separate. | Product requirement | High | Requires human approval |
| FR-16 | Consumption | The product must provide at least one reusable currency-safe consumption example. | Product requirement | High | Proposed |
| FR-17 | Documentation | The product must document source-to-target mappings and approved transformations. | Product requirement | High | Proposed |
| FR-18 | AI Engineering | The product must demonstrate an AI-assisted source-onboarding or mapping capability that improves an identifiable engineering task. | AI product requirement | High | Proposed |
| FR-19 | AI Evidence | AI usage must include the tool, output, human review, corrections, validation evidence, limitations and future improvements. | Governance requirement | High | Proposed |
| FR-20 | Engineering Quality | Core mappings and quality checks must have automated or executable validation. | Engineering requirement | High | Proposed |
| FR-21 | Usability | The product must provide clear setup and execution instructions. | Engineering requirement | High | Proposed |
| FR-22 | Error Handling | Record-level quality failures and pipeline-level execution failures must remain distinguishable. | Engineering requirement | High | Proposed |
| FR-23 | Portability | The product should avoid undocumented credentials, live services and unnecessary infrastructure dependencies. | Product constraint | Low | Proposed |
