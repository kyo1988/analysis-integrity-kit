"""Inputs on which a check must not pass by default.

A comparison with NaN is false and numpy date casts wrap around silently, so a
check written as "raise if the values are bad" passes when it cannot tell. Most
rejected cases below returned normally in version 0.1.0; the others raised an
error that named the wrong cause.
"""

import numpy as np
import pytest

from analysis_integrity import (
    DegeneratePredictionError,
    EvaluationDetachedError,
    GroupingLeakageError,
    IntervalConsistencyError,
    MirrorCopyError,
    RangeViolationError,
    SchemaDriftError,
    TemporalOrderError,
    WeightTotalError,
    assert_evaluation_uses_fit,
    assert_grouping_precedes_outcome,
    assert_in_range,
    assert_interval_contains_point,
    assert_not_mirror_copy,
    assert_predictions_vary,
    assert_processed_categories,
    assert_temporal_order,
    assert_weight_total,
)

OUTCOME = ("2024-01-01", "2024-12-31")


@pytest.mark.parametrize("n, value", [(1000, 123456789.1), (997, 9876543.21), (100, 98765.43)])
def test_constant_predictions_in_large_units_raise(n, value):
    constant = np.full(n, value)
    assert np.std(constant) > 1e-12  # round-off, which used to read as variation
    with pytest.raises(DegeneratePredictionError, match="constant"):
        assert_predictions_vary(constant)


def test_small_real_variation_in_large_units_passes():
    assert_predictions_vary(123456789.1 + np.array([0.0, 0.01, 0.02]))


def test_noisy_metric_that_ignores_the_fit_raises():
    rng = np.random.default_rng(0)
    with pytest.raises(EvaluationDetachedError, match="not reproducible"):
        assert_evaluation_uses_fit([1.0, 2.0], lambda _params: rng.normal())


def test_seeded_metric_that_uses_the_fit_passes():
    def metric(params):
        return float(np.sum(params) + np.random.default_rng(0).normal())

    assert_evaluation_uses_fit([1.0, 2.0], metric)


def test_round_off_between_identical_runs_passes():
    calls = iter([0.0, 1e-13, -2e-13])  # a threaded sum can differ in the last digits
    assert_evaluation_uses_fit([1.0, 2.0], lambda params: float(np.sum(params)) + next(calls))


def test_noise_comparable_to_the_response_raises():
    calls = iter([0.0, 0.0, 1e-4])  # the default step moves this metric by 5e-3
    with pytest.raises(EvaluationDetachedError, match="not reproducible"):
        assert_evaluation_uses_fit([1.0, 2.0], lambda params: float(np.sum(params)) + next(calls))


def test_one_tolerance_per_row_is_accepted():
    low, point, high = [0.0, 0.0], [-0.1, 1.0], [1.0, 1.0]
    assert_interval_contains_point(low=low, point=point, high=high, tol=np.array([0.2, 0.0]))
    with pytest.raises(IntervalConsistencyError):
        assert_interval_contains_point(low=low, point=point, high=high, tol=np.array([0.0, 0.2]))
    with pytest.raises(IntervalConsistencyError, match="tol"):
        assert_interval_contains_point(low=low, point=point, high=high, tol=np.array([0.2, np.nan]))


def test_compact_date_strings_are_read_as_dates():
    assert_temporal_order(["20231231"], ["2024-01-01"])
    with pytest.raises(TemporalOrderError):  # both used to wrap into arbitrary years
        assert_temporal_order(["20261231"], ["2024-01-01"])
    with pytest.raises(TemporalOrderError, match="could not be read"):
        assert_temporal_order(["202312"], ["2024-01-01"])


def test_missing_pair_does_not_hide_a_mirror_copy():
    copied = np.array([[1, 0.3, np.nan], [0.3, 1, 0.2], [np.nan, 0.2, 1]])
    with pytest.raises(MirrorCopyError):
        assert_not_mirror_copy(copied)


def test_matrix_without_any_measurement_raises():
    with pytest.raises(MirrorCopyError):
        assert_not_mirror_copy(np.full((3, 3), np.nan))


def test_pair_missing_on_one_side_only_is_a_difference():
    assert_not_mirror_copy([[1, 0.3], [np.nan, 1]])


@pytest.mark.parametrize(
    "predictor, target",
    [
        (["2024-05-01", None], ["2024-06-01", "2024-07-01"]),
        ([None, None], ["2024-06-01", "2024-07-01"]),
        (["2024-05-01"], [None]),
        ([np.nan], [1.0]),
        ([], []),
    ],
)
def test_order_that_cannot_be_established_raises(predictor, target):
    with pytest.raises(TemporalOrderError):
        assert_temporal_order(predictor, target)


@pytest.mark.parametrize(
    "predictor",
    [["9999-12-31"], np.array(["9999-12-31"], dtype="datetime64[D]")],
)
def test_far_future_predictor_does_not_wrap_into_the_past(predictor):
    with pytest.raises(TemporalOrderError, match="9999-12-31"):
        assert_temporal_order(predictor, np.array(["2024-01-01"], dtype="datetime64[ns]"))


def test_far_future_target_is_accepted():
    assert_temporal_order(["2024-01-01"], ["9999-12-31"])


def test_nanosecond_order_is_still_resolved():
    early, late = "2024-01-01T00:00:00.000000001", "2024-01-01T00:00:00.000000002"
    assert_temporal_order([early], [late])
    with pytest.raises(TemporalOrderError):
        assert_temporal_order([late], [early])


def test_dates_against_plain_numbers_raise():
    with pytest.raises(TemporalOrderError, match="plain numbers"):
        assert_temporal_order(["2024-01-01"], [20240201])


@pytest.mark.parametrize(
    "group",
    [("2023-01-01", None), ("1800-01-01", "9999-12-31"), ("2023-01-01", "9999-12-31")],
)
def test_open_ended_group_window_raises(group):
    with pytest.raises(GroupingLeakageError) as exc:
        assert_grouping_precedes_outcome(group, OUTCOME)
    assert "inverted" not in str(exc.value)


def test_open_ended_numeric_group_window_raises():
    with pytest.raises(GroupingLeakageError):
        assert_grouping_precedes_outcome((0, np.nan), (4, 8))


def test_open_ended_outcome_window_is_accepted_when_stated():
    assert_grouping_precedes_outcome(("2023-01-01", "2024-01-01"), ("2024-01-01", "9999-12-31"))


def test_empty_interval_input_raises():
    with pytest.raises(IntervalConsistencyError, match="no intervals"):
        assert_interval_contains_point([], [], [])


@pytest.mark.parametrize("tol", [np.nan, np.inf, -1.0])
def test_tolerance_that_disables_the_check_raises(tol):
    with pytest.raises(IntervalConsistencyError, match="tol"):
        assert_interval_contains_point(0.275, 0.462, 0.627, tol=tol)
    with pytest.raises(WeightTotalError, match="tol"):
        assert_weight_total([1.0, 2.0], 5.0, tol=tol)


def test_undefined_range_bound_raises():
    with pytest.raises(RangeViolationError, match="undefined"):
        assert_in_range([348.0], 0.0, np.nan)
    assert_in_range([348.0], 0.0, np.inf)


def test_undefined_weight_total_raises():
    with pytest.raises(WeightTotalError, match="not finite"):
        assert_weight_total(np.ones(2500), np.nan)


def test_a_bare_string_is_not_a_set_of_categories():
    # One language code as the sole category is the recorded FM-05 incident.
    with pytest.raises(SchemaDriftError, match="'ja'"):
        assert_processed_categories("ja", 2)


def test_numpy_integer_counts_are_accepted():
    assert_processed_categories(np.int64(27), 27)
    with pytest.raises(SchemaDriftError):
        assert_processed_categories(np.int64(1), 27)
