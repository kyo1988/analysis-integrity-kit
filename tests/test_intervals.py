import numpy as np
import pytest

from analysis_integrity import IntervalConsistencyError, assert_interval_contains_point


def test_passes_when_interval_contains_point():
    assert_interval_contains_point(0.014792, 0.016928, 0.015863, name="dop_mad")


def test_passes_for_vectors():
    assert_interval_contains_point([0.0, 1.0], [2.0, 3.0], [1.0, 2.0])


def test_raises_on_divergent_paths():
    # The recorded FM-02 incident: point estimate outside its own interval.
    with pytest.raises(IntervalConsistencyError, match="does not contain"):
        assert_interval_contains_point(0.275, 0.462, 0.627, name="dj_pearson_r")


def test_error_message_reports_expected_and_observed():
    with pytest.raises(IntervalConsistencyError) as exc:
        assert_interval_contains_point(0.275, 0.462, 0.627)
    message = str(exc.value)
    assert "0.275" in message
    assert "0.462" in message
    assert "0.627" in message


def test_raises_on_inverted_interval():
    with pytest.raises(IntervalConsistencyError, match="inverted"):
        assert_interval_contains_point(0.9, 0.1, 0.5)


def test_raises_on_non_finite_input():
    with pytest.raises(IntervalConsistencyError, match="non-finite"):
        assert_interval_contains_point(0.0, np.nan, 0.5)


def test_boundary_point_on_bound_passes():
    assert_interval_contains_point(0.2, 0.6, 0.2)
    assert_interval_contains_point(0.2, 0.6, 0.6)


def test_degenerate_interval_passes_only_at_the_point():
    assert_interval_contains_point(0.5, 0.5, 0.5)
    with pytest.raises(IntervalConsistencyError):
        assert_interval_contains_point(0.5, 0.5, 0.5000001)


def test_tolerance_absorbs_round_off():
    assert_interval_contains_point(0.2, 0.6, 0.6 + 1e-12, tol=1e-9)


def test_reports_count_of_failing_rows():
    with pytest.raises(IntervalConsistencyError, match="2 of 3"):
        assert_interval_contains_point([0, 0, 0], [1, 1, 1], [0.5, 2.0, -1.0])
