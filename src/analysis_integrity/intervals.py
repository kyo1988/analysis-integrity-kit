"""FM-02 — divergent parallel implementations of point and interval estimates."""

from __future__ import annotations

from typing import Any

import numpy as np

from ._args import require_tolerance
from .exceptions import IntervalConsistencyError

__all__ = ["assert_interval_contains_point"]


def assert_interval_contains_point(
    low: Any,
    high: Any,
    point: Any,
    *,
    name: str = "estimate",
    tol: float = 0.0,
) -> None:
    """Assert that each interval estimate contains its own point estimate.

    Failure mode: **FM-02, divergent parallel implementations.** The point
    estimate and the uncertainty estimate are written as two independent code
    paths whose definitions drift apart; neither path is wrong when read alone.

    Incident: a published bootstrap interval of [0.275, 0.462] was reported
    alongside a point estimate of 0.627 for the same quantity, because the
    bootstrap path used a different denominator and collapsed its resample to
    set membership before recomputing.

    This is the cheapest and most effective check in the package. It is one
    line at the call site and it catches the defect before publication.

    Args:
        low: Lower interval bound(s). Scalar or array-like.
        high: Upper interval bound(s). Scalar or array-like.
        point: Point estimate(s) that the interval claims to describe.
        name: Label used in the error message.
        tol: Absolute slack allowed on each bound, for float round-off only.
            Anything larger than round-off should be treated as a defect.

    Raises:
        IntervalConsistencyError: If the input is empty, if any bound pair is
            inverted, if any input or ``tol`` is not finite, or if any point estimate falls outside its interval.
    """
    tol = require_tolerance(
        tol, name=name, label="tol", error=IntervalConsistencyError
    )
    lo = np.asarray(low, dtype=float)
    hi = np.asarray(high, dtype=float)
    pt = np.asarray(point, dtype=float)

    try:
        lo, hi, pt = np.broadcast_arrays(lo, hi, pt)
    except ValueError as exc:  # pragma: no cover - shape error text varies
        raise IntervalConsistencyError(
            f"{name}: low/high/point are not broadcastable "
            f"(shapes {np.shape(low)}, {np.shape(high)}, {np.shape(point)})"
        ) from exc

    if pt.size == 0:
        raise IntervalConsistencyError(f"{name}: no intervals to check")

    finite = np.isfinite(lo) & np.isfinite(hi) & np.isfinite(pt)
    if not np.all(finite):
        idx = int(np.argmin(finite))
        raise IntervalConsistencyError(
            f"{name}: non-finite value at index {idx}: "
            f"low={lo.flat[idx]!r}, high={hi.flat[idx]!r}, point={pt.flat[idx]!r}"
        )

    inverted = lo > hi
    if np.any(inverted):
        idx = int(np.argmax(inverted))
        raise IntervalConsistencyError(
            f"{name}: inverted interval at index {idx}: "
            f"low={lo.flat[idx]:.6g} > high={hi.flat[idx]:.6g}"
        )

    outside = (pt < lo - tol) | (pt > hi + tol)
    if np.any(outside):
        idx = int(np.argmax(outside))
        n_bad = int(np.count_nonzero(outside))
        raise IntervalConsistencyError(
            f"{name}: interval does not contain its point estimate "
            f"({n_bad} of {outside.size} failing). "
            f"First failure at index {idx}: expected point in "
            f"[{lo.flat[idx]:.6g}, {hi.flat[idx]:.6g}], observed {pt.flat[idx]:.6g}"
        )
