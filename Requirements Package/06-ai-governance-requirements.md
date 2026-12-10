# AI and Governance Requirements

## AI Use Case

The solution must demonstrate one bounded AI-assisted engineering activity that improves an identifiable engineering task. The activity is to be selected without pre-selecting a design or implementation technology.

## Human Oversight

AI-generated mappings, quality rules, tests, code, or recommendations must remain proposals until validated and approved by the human engineer.

## Approved AI Activities

Permitted activities include AI-assisted mapping suggestions, AI-generated quality-check proposals, or AI-assisted test or code generation, subject to the selected assessment activity.

## Controlled Execution

The solution must keep proposed AI recommendations separate from approved mappings, rules, test assets, and executable processing configuration.

## Validation Evidence

The final explanation must include observable evidence of the engineering improvement and the human review performed. Unsupported time-saving or accuracy claims must not be made.

## AI and Governance Requirements Register

| ID | Category | Requirement | Authoritative Source | Origin Classification | Priority | Acceptance Criteria Reference | Approval Status |
|---|---|---|---|---|---|---|---|
| AIGR-1 | AI Activity | The solution must identify the engineering problem or opportunity addressed by AI. | `assessment.md` — Part C | Explicit | High | AC-11 | Proposed |
| AIGR-2 | AI Activity | The solution must identify the AI tool used for the selected activity. | `assessment.md` — Part C | Explicit | High | AC-11 | Proposed |
| AIGR-3 | AI Activity | The solution must demonstrate one specific AI-generated output or recommendation, such as a mapping suggestion, quality rule, test, or code output. | `assessment.md` — Part C | Explicit | High | AC-11 | Proposed |
| AIGR-4 | AI Value | The solution must explain a specific engineering improvement demonstrated by the AI-assisted activity. | `assessment.md` — Part C | Explicit | High | AC-11 | Proposed |
| AIGR-5 | AI Evidence | Qualitative improvement claims must cite observable evidence; quantitative claims must cite actual measurements. | Human-directed evidence control | Human-directed | High | AC-11 | Proposed |
| AIGR-6 | AI Validation | AI-generated mappings or recommendations must be validated against the authoritative assessment inputs and schemas. | `assessment.md` — verify AI outputs | Human-directed | High | AC-11 | Proposed |
| AIGR-7 | Human Approval | AI-generated outputs must be treated as proposals and require explicit human authority to approve, reject, or modify. | Human-directed governance objective | Human-directed | High | AC-11 | Requires human approval |
| AIGR-8 | Human Decisions | The final explanation must identify any human corrections or rejected AI recommendations. | Human-directed evidence and review objective | Human-directed | High | AC-11 | Proposed |
| AIGR-9 | Proposal Separation | Proposed AI-generated mappings, rules, tests, or code must remain separate from approved executable configurations. | Human-directed governance objective | Human-directed | High | AC-11 | Requires human approval |
| AIGR-10 | Controlled Execution | Unapproved AI recommendations must not enter the operational processing path. | Human-directed governance objective | Human-directed | High | AC-11 | Requires human approval |
| AIGR-11 | Traceability | Human decisions approving or modifying an AI recommendation must remain traceable to the original recommendation. | Human-directed governance objective | Human-directed | Medium | AC-11 | Requires human approval |
| AIGR-12 | Determinism | Approved financial and data-processing rules must execute deterministically without AI-generated changes entering the runtime path. | Human-directed governance objective | Human-directed | High | AC-11 | Requires human approval |
| AIGR-13 | Scope | The AI demonstration must use synthetic or assessment data and must not use live or sensitive data. | `assessment.md` — synthetic data context | Derived / Human-directed | High | AC-11, AC-13 | Proposed |
| AIGR-14 | Limitations | The solution must state AI limitations, unresolved concerns, and future enhancement opportunities. | `assessment.md` — Part C | Explicit | Medium | AC-11 | Proposed |
| AIGR-15 | Evidence Integrity | The solution must not claim time, cost, accuracy, or productivity improvement without supporting evidence. | Human-directed evidence control | Human-directed | High | AC-11 | Proposed |
