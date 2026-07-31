"""FM-03 — reversed time direction between predictor and target."""

from __future__ import annotations

from typing import Any

import numpy as np

from .exceptions import TemporalOrderError

__all__ = ["assert_temporal_order"]


def assert_temporal_order(
    predictor_dates: Any,
    target_dates: Any,
    *,
    strict: bool = True,
    name: str = "temporal order",
) -> None:
    """Assert that predictors are observed before the targets they predict.

    Failure mode: **FM-03, reversed time direction.** A shift, lag or diff
    carries the wrong sign. The variable name states the intent, so reading the
    name never reveals the defect, and autocorrelation is close to symmetric, so
    the fit statistics do not reveal it either.

    Incident: a quarterly regression described as predicting the next period
    from the current one used a shifted variable named for the next period that
    actually held the previous one. Coefficients and R-squared were produced as
    usual and were indistinguishable from the intended direction.

    Compare observation dates, not variable names: the whole point is that the
    names cannot be trusted.

    Args:
        predictor_dates: Observation dates of the predictors. Datetime-like or
            numeric, scalar or array-like.
        target_dates: Observation dates of the targets, aligned row-wise with
            ``predictor_dates``.
        strict: If True, require predictor < target. If False, allow equality.
        name: Label used in the error message.

    Raises:
        TemporalOrderError: If the two inputs are not broadcastable, or if any
            row violates the required ordering.
    """
    pred = _as_ordered(predictor_dates, name=name, label="predictor_dates")
    targ = _as_ordered(target_dates, name=name, label="target_dates")

    try:
        pred, targ = np.broadcast_arrays(pred, targ)
    except ValueError as exc:  # pragma: no cover - shape error text varies
        raise TemporalOrderError(
            f"{name}: predictor_dates and target_dates are not broadcastable "
            f"(shapes {np.shape(predictor_dates)}, {np.shape(target_dates)})"
        ) from exc

    bad = pred >= targ if strict else pred > targ
    if np.any(bad):
        idx = int(np.argmax(bad))
        n_bad = int(np.count_nonzero(bad))
        relation = "<" if strict else "<="
        raise TemporalOrderError(
            f"{name}: predictor is not observed before its target "
            f"({n_bad} of {bad.size} rows failing). "
            f"First failure at index {idx}: expected predictor {relation} target, "
            f"observed predictor={pred.flat[idx]}, target={targ.flat[idx]}"
        )


def _as_ordered(values: Any, *, name: str, label: str) -> np.ndarray:
    """Coerce datetime-like or numeric input to a comparable numpy array."""
    arr = np.asarray(values)
    if np.issubdtype(arr.dtype, np.datetime64):
        return arr
    if np.issubdtype(arr.dtype, np.number):
        return arr.astype(float)
    try:
        return arr.astype("datetime64[ns]")
    except (TypeError, ValueError) as exc:
        raise TemporalOrderError(
            f"{name}: {label} could not be read as dates or numbers "
            f"(dtype {arr.dtype})"
        ) from exc
