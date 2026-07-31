import numpy as np
import pytest

from analysis_integrity import (
    DegeneratePredictionError,
    EvaluationDetachedError,
    assert_evaluation_uses_fit,
    assert_predictions_vary,
)


def test_varying_predictions_pass():
    assert_predictions_vary([0.1, 0.4, 2.3, 1.1])


def test_constant_predictor_raises():
    # The recorded FM-06 incident: the sample mean predicted for every unit.
    y = np.full(500, 1.37)
    with pytest.raises(DegeneratePredictionError, match="effectively constant"):
        assert_predictions_vary(y, name="nbd_pred")


def test_constant_predictor_message_reports_observed_std():
    with pytest.raises(DegeneratePredictionError) as exc:
        assert_predictions_vary(np.full(10, 1.37))
    message = str(exc.value)
    assert "over 10 predictions" in message
    assert "1.37" in message


def test_empty_vector_raises():
    with pytest.raises(DegeneratePredictionError, match="empty"):
        assert_predictions_vary([])


def test_single_prediction_raises():
    with pytest.raises(DegeneratePredictionError, match="single prediction"):
        assert_predictions_vary([1.0])


def test_non_finite_predictions_raise():
    with pytest.raises(DegeneratePredictionError, match="not finite"):
        assert_predictions_vary([1.0, np.nan, 3.0])


def test_near_constant_vector_raises_under_a_wider_threshold():
    assert_predictions_vary([1.0, 1.0 + 1e-9])
    with pytest.raises(DegeneratePredictionError):
        assert_predictions_vary([1.0, 1.0 + 1e-9], min_std=1e-6)


def _fitted_metric(params):
    return float(np.sum(np.asarray(params, dtype=float) ** 2))


def test_evaluation_that_uses_the_fit_passes():
    assert_evaluation_uses_fit([1.5, 0.4], _fitted_metric)


def test_evaluation_that_ignores_the_fit_raises():
    # The recorded FM-06 incident: the metric was invariant to the parameters.
    def detached_metric(_params):
        return -7e-06

    with pytest.raises(EvaluationDetachedError, match="insensitive"):
        assert_evaluation_uses_fit([1.5, 0.4], detached_metric, name="nbd_r2")


def test_custom_perturbation_callable_is_used():
    def perturb(params):
        return [p * 2 for p in params]

    assert_evaluation_uses_fit([1.5, 0.4], _fitted_metric, perturb=perturb)


def test_non_scalar_metric_raises():
    with pytest.raises(EvaluationDetachedError, match="scalar"):
        assert_evaluation_uses_fit([1.0], lambda p: [1.0, 2.0])


def test_non_finite_metric_raises():
    with pytest.raises(EvaluationDetachedError, match="non-finite"):
        assert_evaluation_uses_fit([1.0], lambda p: float("nan"))


def test_empty_fit_result_raises():
    with pytest.raises(EvaluationDetachedError, match="empty"):
        assert_evaluation_uses_fit([], _fitted_metric)


def test_tolerance_treats_a_tiny_move_as_no_move():
    with pytest.raises(EvaluationDetachedError):
        assert_evaluation_uses_fit([1.0], _fitted_metric, perturb=1e-12, tol=1e-6)
