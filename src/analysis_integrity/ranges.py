"""FM-10 — a variable holds a different quantity than its name states."""

from __future__ import annotations

from typing import Any

import numpy as np

from .exceptions import RangeViolationError

__all__ = ["assert_in_range"]


def assert_in_range(
    values: Any,
    low: float,
    high: float,
    *,
    inclusive: bool = True,
    name: str = "values",
) -> None:
    """Assert that a variable stays inside the range implied by its construct.

    Failure mode: **FM-10, semantic drift of a variable name.** A variable is
    reassigned somewhere in the pipeline and keeps its old name. Nothing fails;
    only the interpretation is wrong.

    Incident: a variable named for buyer penetration in fact held the total
    review count per product identifier. The reported correlation of -0.280 was
    therefore not a relationship involving penetration at all. Asserting
    penetration in [0, 1] would have caught it in one line.

    Range assertions are cheap and only work if they are placed where the
    construct is defined, not where the value happens to be convenient.

    Args:
        values: Values to check. Scalar or array-like.
        low: Declared lower bound.
        high: Declared upper bound.
        inclusive: If True, bounds are allowed values; if False, they are not.
        name: Label used in the error message.

    Raises:
        RangeViolationError: If the input is empty, if bounds are inverted or
            NaN, if any value is non-finite, or if any value leaves the range.
    """
    arr = np.asarray(values, dtype=float)
    flat = arr.ravel()

    if flat.size == 0:
        raise RangeViolationError(f"{name}: no values to check")

    lo = float(low)
    hi = float(high)
    if np.isnan(lo) or np.isnan(hi):
        raise RangeViolationError(
            f"{name}: declared range is undefined, low={lo!r}, high={hi!r}"
        )
    if lo > hi:
        raise RangeViolationError(
            f"{name}: declared range is inverted, low={lo:.6g} > high={hi:.6g}"
        )

    if not np.all(np.isfinite(flat)):
        n_bad = int(np.count_nonzero(~np.isfinite(flat)))
        raise RangeViolationError(
            f"{name}: {n_bad} of {flat.size} values are not finite"
        )

    outside = (flat < lo) | (flat > hi) if inclusive else (flat <= lo) | (flat >= hi)
    if np.any(outside):
        idx = int(np.argmax(outside))
        n_bad = int(np.count_nonzero(outside))
        bounds = f"[{lo:.6g}, {hi:.6g}]" if inclusive else f"({lo:.6g}, {hi:.6g})"
        raise RangeViolationError(
            f"{name}: value leaves its declared range "
            f"({n_bad} of {flat.size} outside {bounds}). "
            f"First failure at index {idx}: observed {float(flat[idx]):.6g}. "
            f"Observed range [{float(flat.min()):.6g}, {float(flat.max()):.6g}]"
        )
