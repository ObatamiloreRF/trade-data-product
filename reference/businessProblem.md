# Business Problem — Global Markets Trade Data Product

## 1. Business Context

A Global Markets business receives trade information from multiple source systems, including a Trading System and a Trading Platform.

Although these systems capture similar business attributes, differences in field names, data formats and representations create challenges in consolidating, validating and consuming trade information consistently.

These inconsistencies make it difficult for downstream consumers to obtain a reliable and standardized view of trading activity across source systems.

Additionally, as the business evolves, new trading platforms and data sources may be introduced. These sources may contain comparable trade information but use different schemas, naming conventions, data formats and representations.

Repeatedly developing source-specific solutions increases engineering effort, introduces maintenance complexity and creates a risk of inconsistent data quality and transformation practices.

## 2. Business Objective

Establish a reliable, reusable and extensible Trade Data Product that enables consistent consumption of trade information originating from multiple source systems.

The product should support recurring processing of existing sources and controlled onboarding of additional compatible trade sources without requiring significant redesign of the existing solution.

## 3. Expected Product Capabilities

The Trade Data Product should:

- Ingest trade information from multiple source systems.
- Investigate and profile source datasets to understand their structure, characteristics and data quality.
- Identify and appropriately handle data quality issues.
- Support reusable and consistent data cleansing and standardization.
- Map source-specific representations into a common Trade data model.
- Preserve source provenance and record traceability.
- Calculate trade values consistently and accurately.
- Validate and reconcile processed trade information.
- Publish a consolidated, reusable Trade dataset.
- Support downstream business consumption of standardized trade information.
- Support recurring processing of previously onboarded source systems.
- Enable controlled onboarding of additional compatible trade sources.
- Leverage AI to improve the efficiency and quality of data engineering activities while maintaining appropriate human oversight.

## 4. Core Trade Attributes

The common Trade data model should represent the following business attributes:

- Trade identifier
- Source system
- Book
- Instrument
- Units
- Price
- Currency
- Trade value

## 5. Recurring Source Processing

The business requires the ability to repeatedly process trade information received from previously onboarded source systems.

Established and approved data cleansing, transformation, mapping and validation rules should be reusable across subsequent datasets from these sources.

Known data quality conditions should be handled consistently without requiring repeated manual investigation.

Where unexpected structural changes, unfamiliar data characteristics or unresolved business conditions are identified, the product should support controlled investigation and refinement of processing rules before affected data is incorporated into the canonical Trade dataset.

## 6. New Source Onboarding and Extensibility

The product should accommodate additional trade sources where their business attributes can be reliably mapped to the common Trade data model.

New sources should be investigated and profiled to identify:

- Source structure and data characteristics
- Semantic compatibility with the common Trade model
- Data quality issues
- Data cleansing and standardization requirements
- Transformation and mapping requirements
- Validation requirements
- Outstanding business clarifications

The product should support the establishment of reusable, validated and approved processing rules for newly introduced sources.

Once a source has been successfully assessed, validated and approved, it should be eligible for recurring processing alongside existing sources.

The introduction of additional sources should preserve the integrity of the canonical Trade model, established business rules and downstream consumption outputs while minimizing unnecessary changes to existing processing capabilities.

## 7. AI-Enabled Engineering

The business seeks to leverage AI to improve the efficiency, consistency and quality of data engineering activities, particularly when investigating and onboarding new trade sources.

AI should support engineering activities such as source investigation, identification of data quality issues, cleansing recommendations, transformation recommendations, mapping and validation.

AI-generated recommendations should be subject to appropriate human review, validation and approval before influencing operational data processing.

Financial data integrity and business rule compliance must be maintained throughout the process.

## 8. Available Source Data

Representative datasets are available for two source systems:

- Trading System — Source A
- Trading Platform — Source B

The datasets are provided within the reference directory for requirements analysis, data profiling and solution development.

These datasets are synthetic representations of trade information and do not contain actual Global Markets transactions.

Business rules that cannot be established from the supplied business context or source data must be identified for clarification rather than assumed.

## 9. Expected Business Outcomes

The Trade Data Product is expected to deliver:

- Improved consistency of trade information across source systems.
- Increased confidence in the quality and accuracy of published trade data.
- Improved visibility and traceability of data quality issues.
- Reduced repetitive manual data investigation and processing effort.
- Reduced engineering effort when integrating additional trade sources.
- Improved maintainability and reusability of data processing capabilities.
- Consistent processing of trade information over time.
- Reliable and standardized data for downstream business consumption.
- Improved engineering efficiency through responsible use of AI.