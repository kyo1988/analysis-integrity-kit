"""Validation of the arguments that decide whether a check can fail at all."""

from __future__ import annotations

from .exceptions import IntegrityError


def require_tolerance(
    value: float, *, name: str, label: str, error: type[IntegrityError]
) -> float:
    """Return ``value`` as a float, rejecting NaN, infinite and negative input.

    Every comparison with NaN is false, so a NaN tolerance would switch the
    check off without a trace.
    """
    number = float(value)
    if not 0.0 <= number < float("inf"):
        raise error(
            f"{name}: {label} must be a finite, non-negative number, got {number!r}"
        )
    return number
