# Business Requirements

## Objective

Create a lightweight Trade Data Product that enables consistent, reusable consumption of trade information originating from multiple source systems.

## Business Context

A Global Markets business receives similar trade information from multiple source systems that use different field names and representations. The product must consolidate these inputs into a common trade model, expose data-quality findings, publish reusable trade output, and demonstrate one AI-enabled engineering improvement.

## Business Requirements Register

| ID | Category | Requirement | Authoritative Source | Origin Classification | Priority | Acceptance Criteria Reference | Approval Status |
|---|---|---|---|---|---|---|---|
| BR-1 | Business | The solution must enable consistent consumption of trade data across multiple source systems. | `assessment.md` — Business Scenario | Explicit | High | AC-1 | Proposed |
| BR-2 | Business / Data | Trade data from both source systems must be represented using one common canonical trade model. | `assessment.md` — Part A and Part B | Explicit | High | AC-2, AC-3 | Proposed |
| BR-3 | Business / Data | The consolidated output must preserve the source system associated with each trade record. | `assessment.md` — canonical model: source system | Explicit | High | AC-3 | Proposed |
| BR-4 | Business | Consumers must be able to use a reusable trade dataset or query for at least one documented business consumption purpose. | `assessment.md` — Part B | Explicit | High | AC-8 | Proposed |
| BR-5 | Business | Missing, invalid, duplicate, conflicting, or inconsistent source records must be made visible and traceable rather than silently lost or unexplained. | `assessment.md` — Part A; realistic quality issues may be added | Derived | High | AC-5, AC-6 | Proposed |
| BR-6 | Business | The solution must use synthetic or assessment data and must not require access to live production trading data. | `assessment.md` — synthetic data permission and lightweight assessment scope | Derived / Proposed constraint | Medium | AC-13 | Proposed |
| BR-7 | Business / Governance | AI-assisted engineering work must support human work and remain subject to human review and approval. | Human-directed objective; `assessment.md` — Part C encourages AI tools | Human-directed | High | AC-11 | Proposed; detailed approval rules require decision |
| BR-8 | Business / Engineering Quality | The implementation must remain lightweight, executable, maintainable, and proportionate to the assessment's two-to-three-hour timeframe. | `assessment.md` — estimated effort and challenge scope | Explicit scope / Derived | Medium | AC-12, AC-13 | Proposed |
| BR-9 | Business / Documentation | The solution must document key assumptions, transformations, limitations, and data-quality decisions. | `assessment.md` — Part D | Explicit | High | AC-14 | Proposed |
| BR-10 | Business / Data Quality | Record-level quality findings and final processing outcomes must remain distinguishable and traceable. | Human-directed refinement of `assessment.md` quality handling | Proposed enhancement | Medium | AC-5, AC-6 | Requires human approval |

## Assumptions Requiring Review

- Currency aggregation rules and financial precision policies are not established by this document.
- Source-specific and cross-source trade identifier behavior remains subject to approval.
- The exact AI engineering activity and review evidence remain to be selected.
