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
        TemporalOrderError: If the two inputs are not broadcastable, if there
            are no rows to compare, if any date is missing, or if any row
            violates the required ordering. A missing date is never evidence
            of correct order: drop such rows explicitly before the check.
    """
    pred = _as_ordered(predictor_dates, name=name, label="predictor_dates")
    targ = _as_ordered(target_dates, name=name, label="target_dates")

    pred, targ = _same_unit(pred, targ, name=name)
    try:
        pred, targ = np.broadcast_arrays(pred, targ)
    except ValueError as exc:  # pragma: no cover - shape error text varies
        raise TemporalOrderError(
            f"{name}: predictor_dates and target_dates are not broadcastable "
            f"(shapes {np.shape(predictor_dates)}, {np.shape(target_dates)})"
        ) from exc

    if pred.size == 0:
        raise TemporalOrderError(f"{name}: no rows to compare")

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
    """Coerce datetime-like or numeric input to a comparable numpy array.

    Missing entries are rejected here because every comparison with NaT or NaN
    is false, which would read as "not out of order".
    """
    arr = np.asarray(values)
    if np.issubdtype(arr.dtype, np.datetime64):
        ordered = arr
    elif np.issubdtype(arr.dtype, np.number):
        ordered = arr.astype(float)
    else:
        try:
            ordered = _parse_dates(arr)
        except (TypeError, ValueError, OverflowError) as exc:
            raise TemporalOrderError(
                f"{name}: {label} could not be read as dates or numbers "
                f"(dtype {arr.dtype})"
            ) from exc

    missing = np.isnat(ordered) if ordered.dtype.kind == "M" else np.isnan(ordered)
    if np.any(missing):
        raise TemporalOrderError(
            f"{name}: {label} has {int(np.count_nonzero(missing))} missing "
            f"value(s) in {ordered.size}, first at index {int(np.argmax(missing))}. "
            f"Order cannot be established for a missing date"
        )
    return ordered


def _parse_dates(arr: np.ndarray) -> np.ndarray:
    """Parse to nanoseconds, or to microseconds for dates outside 1677-2262.

    numpy wraps around silently when a date does not fit: 9999-12-31, a common
    open-end sentinel, becomes a date in 1816 at nanosecond resolution.
    """
    arr = np.array([_dashed(v) for v in arr.ravel()], dtype=object).reshape(arr.shape)
    if arr.size and np.any(np.abs(_years(arr.astype("datetime64[D]"))) > 9999):
        raise ValueError("a year beyond 9999 is a misread number, not a date")
    micro = arr.astype("datetime64[us]")
    return arr.astype("datetime64[ns]") if _fits_nanoseconds(micro) else micro


def _dashed(value: Any) -> Any:
    """Read "20240131" as 2024-01-31. numpy takes it for the year 20240131."""
    if isinstance(value, str) and len(value) == 8 and value.isascii() and value.isdigit():
        return f"{value[:4]}-{value[4:6]}-{value[6:]}"
    return value


def _years(arr: np.ndarray) -> np.ndarray:
    return arr[~np.isnat(arr)].astype("datetime64[Y]").astype(int) + 1970


def _fits_nanoseconds(arr: np.ndarray) -> bool:
    years = _years(arr)
    return bool(np.all((years > 1677) & (years < 2262)))


def _same_unit(
    a: np.ndarray, b: np.ndarray, *, name: str
) -> tuple[np.ndarray, np.ndarray]:
    """Bring two arrays to one unit in which neither of them overflows."""
    if (a.dtype.kind == "M") != (b.dtype.kind == "M"):
        raise TemporalOrderError(
            f"{name}: cannot compare dates with plain numbers "
            f"(dtypes {a.dtype} and {b.dtype})"
        )
    if a.dtype == b.dtype:
        return a, b
    unit = "ns" if _fits_nanoseconds(a) and _fits_nanoseconds(b) else "us"
    return a.astype(f"datetime64[{unit}]"), b.astype(f"datetime64[{unit}]")
