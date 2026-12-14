# Source Data Profiling

## Purpose and Scope

This artifact records read-only profiling of the representative datasets supplied for Requirements Analysis. It distinguishes observed source characteristics from approved prototype business rules.

- Source A: `reference/source_data/source_a.csv`
- Source B: `reference/source_data/source_b.csv`
- Physical CSV lines are reported as `line 1` for the header and `line 2` onward for data records. Data-record positions are also reported for clarity where useful.
- Original source values are preserved below. Trimming, uppercasing and numeric conversion are not represented as original values.
- Profiling is not a universal business-rule determination.

## Source Inventory and Dataset Overview

| Dataset | Source identity | Data-record count | Header-field count | Header | Observed file role |
|---|---|---:|---:|---|---|
| Source A | Trading System / Source A | 20 | 6 | `Trade_ID,Book,Instrument,Quantity,Price,Currency` | Representative source dataset |
| Source B | Trading Platform / Source B | 20 | 6 | `Transaction_Ref,Portfolio,Security,Units,Trade_Price,CCY` | Representative source dataset |

Both datasets are parseable CSV files with 6 named header fields and 20 data records.

## Source Schemas

### Source A

| Column | Observed representation | Missing values | Leading/trailing whitespace | Non-finite or invalid observed values |
|---|---|---:|---:|---|
| `Trade_ID` | Text identifier | 0 | 1 value | None |
| `Book` | Text code | 0 | 1 value | None |
| `Instrument` | Text instrument identifier | 0 | 0 | None |
| `Quantity` | Integer text; one invalid text value | 0 | 0 | `abc` |
| `Price` | Two-decimal text; one missing value | 1 | 0 | None observed; missing at `T011` |
| `Currency` | Uppercase text or lowercase `usd` | 0 | 0 | One lowercase representation |

### Source B

| Column | Observed representation | Missing values | Leading/trailing whitespace | Non-finite or invalid observed values |
|---|---|---:|---:|---|
| `Transaction_Ref` | Text identifier | 1 | 0 | None |
| `Portfolio` | Text code | 0 | 0 | None |
| `Security` | Text instrument identifier | 0 | 0 | None |
| `Units` | Integer text; one missing value | 1 | 0 | None observed |
| `Trade_Price` | Two-decimal text | 0 | 0 | None observed |
| `CCY` | Uppercase text; one whitespace-padded lowercase value; one unsupported-format value | 0 | 1 value | `US` requires supported-currency validation |

## Completeness Findings

| Observation ID | Dataset | Data-record position / physical line | Attribute | Observed condition | Representative source value | Impact | Related requirement |
|---|---|---|---|---|---|---|---|
| SDR-10 | Source A | Position 11 / line 12 | `Price` | 1 missing value | `T011,EQ_US,AAPL,90,,USD` | Trade value cannot be calculated safely | DQR-1, DQR-2, DR-7, DQR-14 |
| SDR-11 | Source B | Position 11 / line 12 | `Units` | 1 missing value | `TX110,EQ_US,META,,505.00,USD` | Trade value cannot be calculated safely | DQR-1, DQR-2, DR-6, DQR-14 |
| SDR-13 | Source B | Position 20 / line 21 | `Transaction_Ref` | 1 missing identifier | `,EQ_US,AAPL,20,185.75,USD` | Source-local identity cannot be established | DR-2, DQR-14, DQR-30 |

Per-column completeness counts are included in the source schema tables above.

## Duplicate and Identifier Findings

| Observation ID | Dataset | Records | Observed condition | Representative values | Impact | Related requirement |
|---|---|---|---|---|---|---|
| SDR-3 | Source A | 2 records, one redundant duplicate | `T003` appears at positions 3 and 19 / lines 4 and 20 with identical raw values | `T003,EQ_US,NVDA,50,900.00,USD` | The duplicate group contains two records; under the approved duplicate policy, one valid representative is retained and one redundant copy is excluded traceably | DQR-15, DQR-16 |
| SDR-4 | Source B | 2 records | `TX113` appears at positions 14 and 19 / lines 15 and 20 with conflicting units | `90,156.00,USD` and `95,156.00,USD` | The two records conflict and must not be reduced by arbitrary selection or averaging | DQR-17, DR-20 |
| SDR-5 | Source A | Position 20 / line 21 | `Trade_ID` has leading/trailing whitespace | ` T019 ` in the row ` T019 ,EQ_US,NFLX,15,650.00,USD` | Approved whitespace trimming may affect applicable text attributes; identifier capitalization and meaning must be preserved | DR-11, DR-12 |
| SDR-19 | Both | 20 Source A records and 20 Source B records | No raw cross-source identifier collision is observed | Source A uses `T...`; Source B uses `TX...` | Identifiers remain source-local; no cross-source economic deduplication is justified | DQR-18, DQR-19 |

## Formatting and Consistency Findings

| Observation ID | Dataset | Attribute | Observed condition | Representative source value | Impact | Related requirement |
|---|---|---|---|---|---|---|
| SDR-6 | Source A | `Book` | Meaningful value contains leading/trailing whitespace | ` EQ_US ` | Trim whitespace only under the approved standardization rule | DR-11, DR-12 |
| SDR-7 | Source A | `Currency` | Lowercase representation | `usd` | Currency must normalize to uppercase | FR-8, DR-17, DQR-8 |
| SDR-8 | Source B | `CCY` | Leading/trailing whitespace and lowercase representation | ` gbp ` | Trim whitespace and normalize to uppercase | FR-8, DR-17, DQR-8 |
| SDR-9 | Source B | `CCY` | Unsupported-format representation by the approved prototype scope | `US` | Character length alone must not establish currency validity | DR-17, DQR-8 |

## Financial Validity Observations

| Observation ID | Dataset | Attribute | Observed condition | Representative source value | Requirement disposition |
|---|---|---|---|---|---|
| SDR-12 | Source A | `Quantity` | One non-numeric value | `abc` | Quarantine under DQR-6 and DQR-14 |
| SDR-14 | Both | `Quantity` / `Units` | No negative values observed | — | Negative units are approved as accepted signed activity; this is a prototype rule, not an observed universal rule |
| SDR-15 | Both | `Quantity` / `Units` | No zero or fractional units observed | — | Zero units quarantine; fractional units accept under the approved prototype policy |
| SDR-16 | Both | `Price` / `Trade_Price` | No negative or zero prices observed | — | Negative and zero prices quarantine under the approved prototype policy |
| SDR-18 | Both | Numeric fields | No `NaN` or infinite values observed | — | No source-data instance was observed; defensive quarantine remains required |

Observed numeric ranges:

- Source A finite `Quantity`: 15 to 800; 19 valid integer-text values; `abc` is the single invalid exception.
- Source A finite `Price`: 0.75 to 900.00; 19 finite values; 8 numerically whole values and 11 numerically fractional values. All 19 raw finite representations contain two decimal places.
- Source B finite `Units`: 10 to 900; 19 finite values; all 19 are integers; one missing value is present.
- Source B finite `Trade_Price`: 0.75 to 900.00; 20 finite values; 11 numerically whole values and 9 numerically fractional values. All 20 raw finite representations contain two decimal places.

## Financial Precision Observations

- Source A `Quantity` values have no observed decimal scale; the 19 valid values are integer text and `abc` is the invalid exception.
- Source B `Units` values have no observed decimal scale; all 19 finite values are integer text and one value is missing.
- Source A `Price` has 19 finite raw values, all with two decimal places: eight numerically whole and 11 numerically fractional.
- Source B `Trade_Price` has 20 finite raw values, all with two decimal places: eleven numerically whole and nine numerically fractional.
- Numerical whole/fractional classification is distinct from decimal representation and scale.
- The two Source A `T003` records both contain `900.00`. Source B `TX101` also contains `900.00`; no additional unrelated Source A `900.00` record is implied.
- Approved precision-preserving normalization may occur before duplicate-equivalence evaluation. Lossy conversion is prohibited.

## Currency Observations

Raw-to-normalized currency representations observed:

| Dataset | Raw value | Raw count | Approved normalized value | Result |
|---|---|---:|---|---|
| Source A | `USD` | 11 | `USD` | Supported |
| Source A | `usd` | 1 | `USD` | Approved normalization candidate; not ambiguous |
| Source A | `GBP` | 3 | `GBP` | Supported |
| Source A | `EUR` | 2 | `EUR` | Supported |
| Source A | `CAD` | 3 | `CAD` | Supported |
| Source B | `USD` | 10 | `USD` | Supported |
| Source B | `GBP` | 3 | `GBP` | Supported |
| Source B | ` gbp ` — exact raw value including leading and trailing whitespace | 1 | `GBP` | Trim whitespace and uppercase; supported |
| Source B | `EUR` | 2 | `EUR` | Supported |
| Source B | `CAD` | 3 | `CAD` | Supported |
| Source B | `US` | 1 | No inferred normalization | Unsupported/ambiguous prototype currency; quarantine |

The supported prototype reference is `USD`, `CAD`, `GBP` and `EUR`. Values outside that reference, including `US`, are not corrected by inference.

## Cross-Source Compatibility Observations

- Source A and Source B have comparable trade attributes but different field names and identifier namespaces.
- No identical source-level identifier is observed across the two datasets after trimming empty identifiers.
- Candidate semantic mappings are:
  - `Trade_ID` / `Transaction_Ref` to `trade_id`
  - `Book` / `Portfolio` to `book`
  - `Instrument` / `Security` to `instrument`
  - `Quantity` / `Units` to canonical `units`
  - `Price` / `Trade_Price` to `price`
  - `Currency` / `CCY` to `currency`
- These mappings are approved for the two supplied sources. Future sources require independent semantic assessment and approval.
- Source-local identifier reuse or multiple source systems may represent distinct trades; cross-source matching requires an authoritative matching rule.

## Related Approved Decisions

The observed findings do not establish the following approved prototype policies; they are linked to human-approved prototype decisions:

- Positive, negative and fractional units handling
- Zero units quarantine
- Negative and zero price quarantine
- Missing, non-numeric and non-finite quarantine
- Exact-decimal preservation and trade-value calculation
- Exact duplicate exclusion and conflicting-record quarantine
- Currency trimming, uppercasing and supported-currency validation
- Full snapshot recurring processing
- Source schema and source failure handling
- AI-assisted source onboarding and human approval

## Profiling Limitations

- The supplied datasets are representative, not a comprehensive financial-rule test population.
- Negative quantities, zero quantities, fractional quantities and negative or zero prices were not observed and are not claimed to have been tested by profiling.
- No NaN or infinity values were observed.
- No cross-source economic transaction-equivalence rule can be inferred from identifier names.
- Currency validity is not established beyond the approved four-currency prototype reference.
- Profiling establishes source observations only; detailed cleanup algorithms and serialization remain solution-design concerns.
