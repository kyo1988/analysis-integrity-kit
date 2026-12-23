"""FM-08 — weights computed after the data were collapsed."""

from __future__ import annotations

from typing import Any

import numpy as np

from ._args import require_tolerance
from .exceptions import WeightTotalError

__all__ = ["assert_weight_total"]


def assert_weight_total(
    weights: Any,
    expected_total: float,
    *,
    tol: float = 1e-9,
    name: str = "weights",
) -> None:
    """Assert that a weight vector sums to an independently computed total.

    Failure mode: **FM-08, aggregation-order error.** Weights are counted after
    a deduplication or pivot step, so the variable keeps its original name while
    its content becomes a different quantity.

    Incident: a statistic described as purchase-count weighted was in fact
    weighted by retained buyer counts, because the weights were tallied after
    the frame had been collapsed to one row per user-label pair. The weighted
    and unweighted results were close enough (0.015863 vs 0.015143) that the
    substitution was never questioned.

    Reconcile against a total obtained from the *raw* source, not from the same
    collapsed frame the weights came from — otherwise the check is circular.

    Args:
        weights: Weight vector.
        expected_total: Population total computed independently upstream, e.g.
            the raw transaction count.
        tol: Absolute tolerance on the difference.
        name: Label used in the error message.

    Raises:
        WeightTotalError: If the vector is empty, contains non-finite or
            negative weights, if ``expected_total`` is not finite, or if the sum differs from ``expected_total`` by
            more than ``tol``.
    """
    tol = require_tolerance(tol, name=name, label="tol", error=WeightTotalError)
    arr = np.asarray(weights, dtype=float).ravel()

    if arr.size == 0:
        raise WeightTotalError(f"{name}: weight vector is empty")

    if not np.all(np.isfinite(arr)):
        n_bad = int(np.count_nonzero(~np.isfinite(arr)))
        raise WeightTotalError(
            f"{name}: {n_bad} of {arr.size} weights are not finite"
        )

    if np.any(arr < 0):
        n_bad = int(np.count_nonzero(arr < 0))
        raise WeightTotalError(
            f"{name}: {n_bad} of {arr.size} weights are negative "
            f"(minimum {float(arr.min()):.6g})"
        )

    observed = float(arr.sum())
    expected = float(expected_total)
    if not np.isfinite(expected):
        raise WeightTotalError(
            f"{name}: expected_total is not finite ({expected!r}), "
            f"so there is nothing to reconcile against"
        )
    diff = abs(observed - expected)
    if diff > tol:
        ratio = observed / expected if expected != 0 else float("nan")
        raise WeightTotalError(
            f"{name}: weight total does not match the independent population total. "
            f"Expected {expected:.6g}, observed {observed:.6g} "
            f"(difference {diff:.6g}, ratio {ratio:.6g}, n={arr.size}, tol={tol:.3g})"
        )
