"""FM-06 — the evaluation path does not consume the fitted model."""

from __future__ import annotations

from typing import Any, Callable

import numpy as np

from ._args import require_tolerance
from .exceptions import DegeneratePredictionError, EvaluationDetachedError

__all__ = ["assert_predictions_vary", "assert_evaluation_uses_fit"]

# How many times larger than its own noise a metric's response must be.
_RESPONSE_TO_NOISE = 1000.0


def assert_predictions_vary(
    y_pred: Any,
    *,
    min_std: float = 1e-12,
    name: str = "y_pred",
) -> None:
    """Assert that a prediction vector is not constant.

    Failure mode: **FM-06, evaluation detached from fit.** A constant predictor
    produces a plausible metric and a plausible interpretation while measuring
    nothing about the fitted model.

    Incident: a count-model diagnostic reported an R-squared of about
    -7e-06, which was read as evidence of poor model fit. The evaluation path
    predicted the sample mean for every user, so the metric described a
    constant-mean predictor and said nothing about the fitted distribution.

    Args:
        y_pred: Prediction vector. Scalar input is always a failure.
        min_std: Minimum acceptable standard deviation. Round-off is accounted
            for separately: the computed standard deviation of a constant
            vector is not exactly zero, and it grows with the constant.
        name: Label used in the error message.

    Raises:
        DegeneratePredictionError: If the vector is empty, contains non-finite
            values, or has a standard deviation at or below ``min_std`` or
            below what floating-point round-off alone produces at that scale.
    """
    min_std = require_tolerance(
        min_std, name=name, label="min_std", error=DegeneratePredictionError
    )
    arr = np.asarray(y_pred, dtype=float).ravel()

    if arr.size == 0:
        raise DegeneratePredictionError(f"{name}: prediction vector is empty")

    if not np.all(np.isfinite(arr)):
        n_bad = int(np.count_nonzero(~np.isfinite(arr)))
        raise DegeneratePredictionError(
            f"{name}: {n_bad} of {arr.size} predictions are not finite"
        )

    if arr.size == 1:
        raise DegeneratePredictionError(
            f"{name}: a single prediction cannot vary "
            f"(observed value {float(arr[0]):.6g})"
        )

    # np.std of n copies of 123456789.1 is about 3e-08, not 0, so an absolute
    # threshold alone accepts constant predictions in large units.
    round_off = 4.0 * float(np.finfo(float).eps) * float(np.max(np.abs(arr)))
    threshold = max(min_std, round_off)
    observed = float(np.std(arr))
    if observed <= threshold or arr.min() == arr.max():
        raise DegeneratePredictionError(
            f"{name}: prediction vector is effectively constant. "
            f"Expected std > {threshold:.3g}, observed {observed:.6g} "
            f"over {arr.size} predictions (constant value ~{float(arr[0]):.6g})"
        )


def assert_evaluation_uses_fit(
    fit_result: Any,
    eval_fn: Callable[[Any], Any],
    *,
    perturb: float | Callable[[Any], Any] = 1e-3,
    tol: float = 0.0,
    name: str = "evaluation",
) -> None:
    """Assert that an evaluation responds to a perturbation of the fit result.

    Failure mode: **FM-06, evaluation detached from fit.** If the metric is
    unchanged when the fitted parameters change, the evaluation path is not
    reading the fitted model, whatever its name says.

    Incident: parameter estimation for a count model ran and reported
    parameters, while the evaluation path scored a constant predictor. The
    reported goodness-of-fit was invariant to those parameters.

    Args:
        fit_result: The fitted parameters, as returned by the fit step.
        eval_fn: Callable mapping a fit result to a scalar metric.
        perturb: Either a relative step size applied to a numeric
            ``fit_result``, or a callable returning a perturbed fit result.
        tol: Absolute change below which the metric counts as unchanged.
            Two evaluations of the same fit may differ by up to ``tol``, or by
            up to a thousandth of the response to the perturbation, so that
            round-off in a threaded sum does not fail the check.
        name: Label used in the error message.

    Raises:
        EvaluationDetachedError: If ``eval_fn`` returns a non-finite or
            non-scalar value, if the metric moves by at most ``tol`` under the
            perturbation, or if it moves comparably with no perturbation at
            all. In the last case the change cannot be attributed to the fit;
            fix the random seed inside ``eval_fn``.
    """
    tol = require_tolerance(
        tol, name=name, label="tol", error=EvaluationDetachedError
    )
    if callable(perturb):
        perturbed = perturb(fit_result)
    else:
        params = np.asarray(fit_result, dtype=float)
        if params.size == 0:
            raise EvaluationDetachedError(
                f"{name}: fit_result is empty, nothing to perturb"
            )
        perturbed = params + float(perturb) * (np.abs(params) + 1.0)

    baseline = _as_metric(eval_fn(fit_result), name=name, label="baseline")
    moved = _as_metric(eval_fn(perturbed), name=name, label="perturbed")

    delta = abs(moved - baseline)
    if delta <= tol:
        raise EvaluationDetachedError(
            f"{name}: metric is insensitive to the fitted parameters. "
            f"Expected |change| > {tol:.3g} under perturbation {perturb!r}, "
            f"observed {delta:.6g} (baseline {baseline:.6g}, perturbed {moved:.6g})"
        )

    repeated = _as_metric(eval_fn(fit_result), name=name, label="repeated")
    drift = abs(repeated - baseline)
    allowed = max(tol, delta / _RESPONSE_TO_NOISE)
    if drift > allowed:
        raise EvaluationDetachedError(
            f"{name}: metric is not reproducible for an unchanged fit, so its "
            f"response to the perturbation proves nothing. Expected |change| <= "
            f"{allowed:.3g} between two identical evaluations, observed {drift:.6g} "
            f"(first {baseline:.6g}, repeated {repeated:.6g}). Fix the random "
            f"seed inside eval_fn, or raise tol above the noise"
        )


def _as_metric(value: Any, *, name: str, label: str) -> float:
    arr = np.asarray(value, dtype=float)
    if arr.size != 1:
        raise EvaluationDetachedError(
            f"{name}: eval_fn must return a scalar metric, "
            f"{label} evaluation returned shape {arr.shape}"
        )
    metric = float(arr.reshape(()))
    if not np.isfinite(metric):
        raise EvaluationDetachedError(
            f"{name}: {label} evaluation returned a non-finite metric ({metric!r})"
        )
    return metric
