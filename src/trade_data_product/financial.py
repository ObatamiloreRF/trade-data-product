"""Exact Decimal parsing and arithmetic helpers for the shared processing engine."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation, Inexact, Overflow, Rounded, localcontext
from typing import Iterable


def coefficient_digits(value: Decimal) -> int:
    return len(value.as_tuple().digits)


def exact_multiply(left: Decimal, right: Decimal) -> Decimal:
    """Multiply two finite Decimals with enough precision to retain the exact coefficient."""
    if not left.is_finite() or not right.is_finite():
        raise InvalidOperation("Financial multiplication requires finite operands")

    required = coefficient_digits(left) + coefficient_digits(right) + 2
    with localcontext() as context:
        context.prec = max(required, 28)
        context.traps[Inexact] = True
        context.traps[Rounded] = True
        context.traps[Overflow] = True
        return left * right


def exact_sum(values: Iterable[Decimal]) -> Decimal:
    """Sum finite Decimals exactly with operand-count and exponent-aware precision."""
    items = list(values)
    if any(not value.is_finite() for value in items):
        raise InvalidOperation("Financial aggregation requires finite operands")
    if not items:
        return Decimal("0")

    minimum_exponent = min(value.as_tuple().exponent for value in items)
    maximum_adjusted = max(value.adjusted() for value in items)
    carry_digits = len(str(len(items)))
    coefficient_span = max(1, maximum_adjusted - minimum_exponent + 1)
    required = max(28, coefficient_span + carry_digits + 2)

    with localcontext() as context:
        context.prec = required
        context.traps[Inexact] = True
        context.traps[Rounded] = True
        context.traps[Overflow] = True
        total = Decimal("0")
        for value in items:
            total = total + value
        return total


def exact_abs(value: Decimal) -> Decimal:
    """Return an exact absolute value in a controlled context."""
    if not value.is_finite():
        raise InvalidOperation("Absolute value requires a finite Decimal")
    with localcontext() as context:
        context.prec = max(coefficient_digits(value) + 2, 28)
        context.traps[Inexact] = True
        context.traps[Rounded] = True
        context.traps[Overflow] = True
        return abs(value)
