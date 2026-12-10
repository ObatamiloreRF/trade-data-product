# Consumption Design

## Scope

Define the reusable consumption output and primary currency-safe business aggregation.

## Primary Consumption Example

The primary example is traded value by book and currency, with trade count included.

No monetary values are aggregated across currencies.

## Proposed Consumption Dimensions

- `book`
- `currency`
- `trade_value` or approved gross/signed measure
- `trade_count`

## Aggregation Rule

```text
Trade count = count of Published canonical trades in the book/currency group
Traded value = sum of approved trade_value values within the same book/currency group
```

The currency dimension is mandatory for monetary aggregation.

## Currency Handling

- Currency values are normalized before aggregation.
- No FX conversion is performed.
- A group is not combined with any different currency code.
- Unsupported currency values are not Published until an approved validation policy permits them.

## Trade-Value Interpretation

- `trade_value` is quantity multiplied by price.
- Negative quantities may produce signed values under the proposed equity rule.
- The consumption output must label the measure clearly if signed values are used.
- Gross monetary value requires a separate approved gross calculation and must not be mislabeled as net or signed traded value.

## Consumption Output Contract

Proposed CSV columns:

```text
book,currency,trade_count,traded_value
```

If separate net and gross measures are approved, add separate columns rather than combining or ambiguous naming.

## Alternative Consumption Examples

- Volume by currency
- Trade count by book
- Trade count by instrument

Volume by currency can supplement the primary example and does not require FX conversion.

## Independently Defined Baseline Results

Package 4 or Package 5 will verify consumption results independently of implementation behavior. Baseline expected totals must be calculated from approved source values and separately recorded.

## Requirements Mapping

| Requirement ID | Design Decision | Design Component | Status |
|---|---|---|---|
| BR-4 | Reusable consumption output | Consumption engine | Designed |
| FR-16 | At least one consumption example | Traded value by book/currency | Designed |
| DR-25 to DR-26 | Currency-safe aggregation | Consumption grouping | Designed |
| PAC-8 | Observable and documented consumption evidence | pytest or output validation | Verification pending |
| PAC-9 | Consolidated canonical output available | Publication stage | Verification pending |
