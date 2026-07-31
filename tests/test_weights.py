import numpy as np
import pytest

from analysis_integrity import WeightTotalError, assert_weight_total


def test_matching_total_passes():
    assert_weight_total([3.0, 1.0, 6.0], 10.0, name="purchase_count_weights")


def test_collapsed_weights_raise():
    # The recorded FM-08 incident: weights tallied after the frame was
    # collapsed to one row per user-label pair, so they counted retained
    # buyers rather than purchases.
    raw_transactions = 10_000
    collapsed_weights = np.ones(2_500)
    with pytest.raises(WeightTotalError, match="does not match"):
        assert_weight_total(collapsed_weights, raw_transactions, name="dop_weights")


def test_error_message_reports_expected_observed_and_ratio():
    with pytest.raises(WeightTotalError) as exc:
        assert_weight_total(np.ones(2_500), 10_000)
    message = str(exc.value)
    assert "10000" in message
    assert "2500" in message
    assert "ratio" in message


def test_empty_weights_raise():
    with pytest.raises(WeightTotalError, match="empty"):
        assert_weight_total([], 0.0)


def test_negative_weights_raise():
    with pytest.raises(WeightTotalError, match="negative"):
        assert_weight_total([2.0, -1.0], 1.0)


def test_non_finite_weights_raise():
    with pytest.raises(WeightTotalError, match="not finite"):
        assert_weight_total([1.0, np.inf], 1.0)


def test_tolerance_absorbs_float_summation_error():
    weights = [0.1, 0.2]  # sums to 0.30000000000000004
    with pytest.raises(WeightTotalError):
        assert_weight_total(weights, 0.3, tol=0.0)
    assert_weight_total(weights, 0.3, tol=1e-9)


def test_zero_expected_total_is_reported_without_dividing_by_zero():
    with pytest.raises(WeightTotalError, match="nan"):
        assert_weight_total([1.0], 0.0)
