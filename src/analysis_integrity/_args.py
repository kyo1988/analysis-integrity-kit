"""Validation of the arguments that decide whether a check can fail at all."""

from __future__ import annotations

from typing import Any

import numpy as np

from .exceptions import IntegrityError


def require_tolerance(
    value: Any, *, name: str, label: str, error: type[IntegrityError]
) -> Any:
    """Return ``value`` as a float, rejecting NaN, infinite and negative input.

    An array of tolerances, one per row, is returned as an array.

    Every comparison with NaN is false, so a NaN tolerance would switch the
    check off without a trace.
    """
    numbers = np.asarray(value, dtype=float)
    if not np.all((numbers >= 0.0) & (numbers < np.inf)):
        raise error(
            f"{name}: {label} must be a finite, non-negative number, got {value!r}"
        )
    return float(numbers.item()) if numbers.size == 1 else numbers
