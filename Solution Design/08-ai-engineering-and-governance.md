# AI Engineering and Governance

## Scope

Design the AI-assisted source-to-target mapping capability as a separate engineering workflow with human approval and observable evidence.

## AI Engineering Objective

Improve source-onboarding speed and quality by proposing mappings from source schema information to the canonical Trade contract.

This is not a runtime trade-record decision system.

## Selected AI Activity

AI-assisted source-to-target mapping and source onboarding.

The primary output is a structured mapping proposal containing:

- Source field
- Proposed canonical field
- Confidence or uncertainty
- Rationale
- Potential ambiguity
- Suggested validation rule

## Workflow

```mermaid
flowchart LR
    S[Source Schema] --> I[AI Mapping Input]
    C[Canonical Contract] --> I
    I --> A[AI Mapping Proposal]
    A --> V[Deterministic Structural Validation]
    V --> H[Human Review]
    H -->|Approve| P[Approved Mapping Configuration]
    H -->|Reject or Modify| R[Rejected or Corrected Proposal]
    P --> X[Runtime Configuration Validation]
    X --> T[Deterministic Pipeline]
```

## Proposal Format

Each proposed mapping includes:

- Source field name
- Proposed canonical field
- Mapping rationale
- Confidence label
- Known uncertainty
- Proposed correction or validation rule
- Decision status

## Deterministic Validation

Before human review, validate:

- Source column existence
- Canonical attribute existence
- No duplicate canonical target assignment
- Required field coverage
- Compatible proposed data type
- No direct AI write to runtime configuration

## Human Review

A human engineer has authority to approve, reject or modify a mapping and record the decision against the original AI proposal.

## Proposal and Approval Separation

- AI proposals remain proposed configuration.
- Approved mappings are stored separately.
- Runtime processing loads only approved configuration.
- Unapproved proposals cannot enter operational processing.
- AI-generated corrections may not alter trade records directly.

## Runtime Governance

- The operational pipeline requires no live LLM connection.
- Runtime configuration is validated against the canonical contract.
- Processing is deterministic after approval.
- AI availability does not affect canonical transformation execution.

## Evidence and Improvement

The final evidence will record:

- AI tool used
- Schema and canonical contract inputs
- Generated proposal
- Human corrections
- Structural validation result
- Observable engineering improvement
- Limitations
- Future improvement opportunities

Quantitative claims require actual measurements. Qualitative claims require observable evidence. No performance or accuracy metric may be fabricated.

## Limitations

- AI may misinterpret semantically similar fields.
- AI cannot replace human approval for financial or identity rules.
- AI proposals may lack source-domain context.
- Mapping evidence does not establish financial correctness without independent validation.

## Requirements Mapping

| Requirement ID | Design Decision | Design Component | Status |
|---|---|---|---|
| FR-18, FR-19 | AI-assisted mapping demonstration | AI onboarding workflow | Designed |
| AIGR-1 to AIGR-6 | Tool, output and validation evidence | Proposal and review evidence | Designed |
| AIGR-7 to AIGR-12 | Human approval and runtime separation | Governance workflow | Designed |
| AIGR-13 | Synthetic or authorized test data only | AI input scope | Designed |
| AIGR-14 to AIGR-15 | Limitations and evidence integrity | Final AI demonstration | Designed |
| PAC-11 | Observable AI governance evidence | Review trail and structural validation | Verification pending |
