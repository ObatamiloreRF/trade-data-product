# Product Acceptance Criteria

| ID | Requirement Reference | Criterion | Verification Method | Expected Evidence | Approval Status | Status |
|---|---|---|---|---|---|---|
| PAC-1 | FR-1, FR-3 | Source A data is ingested and identified with Source A provenance. | Execute the approved source ingestion test. | Successful read and reconciled record count. | Proposed | Not validated |
| PAC-2 | FR-2, FR-4 | Source B data is ingested and identified with Source B provenance. | Execute the approved source ingestion test. | Successful read and reconciled record count. | Proposed | Not validated |
| PAC-3 | FR-5, FR-6, FR-9 | Source fields map into canonical attributes without changing source meaning. | Review mappings and execute canonical transformation tests. | Mapping evidence, canonical fields and source lineage. | Proposed | Not validated |
| PAC-4 | FR-7, FR-8 | Approved numeric and currency rules produce canonical values consistently. | Execute type and formatting validation tests. | Accepted values and traceable quality findings. | Requires approval for numeric and currency policies | Not validated |
| PAC-5 | FR-11, FR-12 | Missing, invalid, duplicate and conflicting records produce traceable quality findings. | Execute representative quality test scenarios. | Finding records with rule, source and disposition context. | Requires approval for final dispositions | Not validated |
| PAC-6 | BR-5, FR-14, FR-15 | Every input record has exactly one final disposition or an explicit pipeline-processing failure. | Reconcile inputs, findings and outputs. | Reconciliation evidence with no unexplained loss or duplication. | Requires approval for category details | Not validated |
| PAC-7 | FR-10 | Accepted trade value is calculated only under approved formula and precision rules. | Execute independently calculated financial tests. | Formula, precision and test evidence. | Requires human approval | Not validated |
| PAC-8 | FR-16 | A reusable currency-safe consumption output is available. | Execute or review the consumption test. | Aggregation grouped by approved dimensions and currency. | Requires human approval | Not validated |
| PAC-9 | FR-13 | A consolidated canonical Trade dataset is produced. | Validate canonical publication output. | Canonical records with source provenance. | Proposed | Not validated |
| PAC-10 | FR-17 | All source fields and derived fields have documented mappings. | Compare source schemas to mapping documentation. | Complete reviewed mapping register. | Proposed | Not validated |
| PAC-11 | FR-18, FR-19 | AI-assisted mapping output is reviewed, validated and evidence-backed. | Review AI proposal and human approval trail. | Proposal, corrections, structural validation and limitations. | Proposed | Not validated |
| PAC-12 | FR-20, FR-21, FR-22 | Core processing, tests and setup instructions are reproducible and readable. | Run tests and documented setup. | Test results and successful execution evidence. | Proposed | Not validated |
| PAC-13 | FR-21, FR-23 | The product runs without undocumented credentials or live services. | Reproduce setup in a clean local environment. | Successful setup or clearly documented limitation. | Proposed | Not validated |
| PAC-14 | FR-22 | Pipeline and record-level failures remain distinguishable and traceable. | Test missing input, malformed record and execution failures. | Clear stage errors and quality findings. | Proposed | Not validated |
