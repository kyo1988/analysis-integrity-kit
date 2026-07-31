import numpy as np
import pytest

from analysis_integrity import RangeViolationError, assert_in_range


def test_values_inside_the_declared_range_pass():
    assert_in_range([0.02, 0.41, 0.98], 0.0, 1.0, name="penetration")


def test_review_counts_stored_as_penetration_raise():
    # The recorded FM-10 incident: a variable named for buyer penetration in
    # fact held total review counts per product identifier.
    review_counts = np.array([12.0, 348.0, 5.0])
    with pytest.raises(RangeViolationError, match="leaves its declared range"):
        assert_in_range(review_counts, 0.0, 1.0, name="penetration")


def test_error_message_reports_the_observed_extent():
    with pytest.raises(RangeViolationError) as exc:
        assert_in_range([0.4, 348.0, 5.0], 0.0, 1.0, name="penetration")
    message = str(exc.value)
    assert "348" in message
    assert "2 of 3" in message


def test_bounds_are_included_by_default():
    assert_in_range([0.0, 1.0], 0.0, 1.0)


def test_exclusive_bounds_reject_the_endpoints():
    with pytest.raises(RangeViolationError):
        assert_in_range([0.0], 0.0, 1.0, inclusive=False)
    assert_in_range([0.5], 0.0, 1.0, inclusive=False)


def test_scalar_input_is_accepted():
    assert_in_range(0.5, 0.0, 1.0)
    with pytest.raises(RangeViolationError):
        assert_in_range(1.5, 0.0, 1.0)


def test_open_upper_bound_supports_count_like_constructs():
    assert_in_range([1.0, 4.0, 99.0], 1.0, np.inf, name="frequency")
    with pytest.raises(RangeViolationError):
        assert_in_range([0.5], 1.0, np.inf, name="frequency")


def test_empty_input_raises():
    with pytest.raises(RangeViolationError, match="no values"):
        assert_in_range([], 0.0, 1.0)


def test_inverted_bounds_raise():
    with pytest.raises(RangeViolationError, match="inverted"):
        assert_in_range([0.5], 1.0, 0.0)


def test_non_finite_values_raise():
    with pytest.raises(RangeViolationError, match="not finite"):
        assert_in_range([0.5, np.nan], 0.0, 1.0)
