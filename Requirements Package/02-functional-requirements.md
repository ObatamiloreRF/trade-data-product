# Functional Requirements

## Scope

The product must ingest approved trade sources, map them into a canonical structure, apply approved quality rules, reconcile source records, publish validated output and provide reusable consumption.

## Functional Requirements Register

| ID | Category | Requirement | Origin Classification | Priority | Approval Status |
|---|---|---|---|---|---|
| FR-1 | Ingestion | The product must read the supplied Source A trade data. | Product requirement | High | Approved prototype |
| FR-2 | Ingestion | The product must read the supplied Source B trade data. | Product requirement | High | Approved prototype |
| FR-3 | Mapping | The product must support Source A fields for identifier, book, instrument, units, price and currency. | Product requirement | High | Approved prototype |
| FR-4 | Mapping | The product must support Source B fields for identifier, portfolio, security, units, trade price and currency. | Product requirement | High | Approved prototype |
| FR-5 | Canonical Mapping | The product must map both source schemas into the canonical Trade attributes. | Product requirement | High | Approved prototype |
| FR-6 | Standardization | Canonical field names and approved text normalization must not change source business meaning. | Product requirement | High | Approved prototype |
| FR-7 | Transformation | Units and price values must be validated and represented using approved precision-preserving processing. | Product requirement | High | Approved prototype |
| FR-8 | Standardization | The product must trim applicable leading and trailing whitespace, normalize currencies to uppercase and validate currencies against the approved reference. | Product requirement | High | Approved prototype |
| FR-9 | Provenance | The product must preserve the originating source system on every canonical trade. | Product requirement | High | Approved prototype |
| FR-10 | Calculation | The product must calculate trade value as units multiplied by price using approved validity and precision rules. | Derived product requirement | High | Approved prototype |
| FR-11 | Quality Handling | Every input record in a successfully completed run must receive exactly one final disposition: Published, Quarantined or Excluded. | Product requirement | High | Approved prototype |
| FR-12 | Uniqueness | The product must evaluate source-local identity using `(source_system, trade_id)`, distinguish exact duplicates and conflicts and preserve cross-source records separately. | Product requirement | High | Approved prototype |
| FR-13 | Publication | The product must publish a consolidated standardized Trade snapshot containing accepted records. | Product requirement | High | Approved prototype |
| FR-14 | Traceability | Rejected, quarantined or excluded records must remain identifiable through quality findings or exception records. | Product requirement | High | Approved prototype |
| FR-15 | Reconciliation | Every input record must be accounted for separately from quality findings and final dispositions. | Product requirement | High | Approved prototype |
| FR-16 | Consumption | The product must provide reusable trade counts, signed traded value and gross traded value grouped safely by approved book and currency dimensions. | Product requirement | High | Approved prototype |
| FR-17 | Documentation | The product must document source-to-target mappings and approved transformations. | Product requirement | High | Approved prototype |
| FR-18 | AI Engineering | The product must demonstrate bounded AI-assisted source onboarding that can investigate schema and quality, recommend cleansing, transformation, mapping and validation and identify semantic ambiguity. | AI product requirement | High | Approved prototype |
| FR-19 | AI Evidence | AI usage must document rationale, uncertainty, human review, corrections or rejection, validation evidence, limitations and observable engineering improvement. | Governance requirement | High | Approved prototype |
| FR-20 | Engineering Quality | Core mappings and quality checks must have automated or executable validation. | Engineering requirement | High | Approved prototype |
| FR-21 | Usability | The product must provide clear setup and execution instructions. | Engineering requirement | High | Approved prototype |
| FR-22 | Error Handling | Record-level quality failures, source-level failures and pipeline-level failures must remain distinguishable. | Engineering requirement | High | Approved prototype |
| FR-23 | Portability | The recurring pipeline must not require an undocumented credential or live AI service. | Product constraint | Medium | Approved prototype |
| FR-24 | Recurring Processing | The product must repeatedly process the complete approved input snapshot and regenerate canonical and consumption outputs deterministically. | Product requirement | High | Approved prototype |
| FR-25 | Profiling | Workflow A must perform source compatibility checks and automated profiling before recurring processing changes outputs. | Product requirement | High | Approved prototype |
| FR-26 | Structural Change | Additional unused columns may continue processing, changed column order may continue if attributes remain reliable, and missing or renamed required columns must trigger controlled source handling. | Product requirement | High | Approved prototype |
| FR-27 | Source Onboarding | Workflow B must investigate an unfamiliar source, assess compatibility and quality, obtain human approval and establish approved reusable rules before recurring processing. | Product requirement | High | Approved prototype |
| FR-28 | Snapshot Safety | A failed or incomplete required source or pipeline execution must not replace a previously successful published snapshot with incomplete results. | Product requirement | High | Approved prototype |
