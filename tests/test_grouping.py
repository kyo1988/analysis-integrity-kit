import pytest

from analysis_integrity import GroupingLeakageError, assert_grouping_precedes_outcome


def test_fixed_prior_window_passes():
    assert_grouping_precedes_outcome(
        ("2023-01-01", "2023-12-31"),
        ("2024-01-01", "2024-12-31"),
        name="volume_quartiles",
    )


def test_same_window_grouping_raises():
    # The recorded FM-04 incident: purchase-volume quartiles recomputed inside
    # each quarter rather than from a fixed prior window.
    quarter = ("2024-01-01", "2024-03-31")
    with pytest.raises(GroupingLeakageError, match="overlaps"):
        assert_grouping_precedes_outcome(quarter, quarter, name="volume_quartiles")


def test_error_message_reports_both_windows():
    with pytest.raises(GroupingLeakageError) as exc:
        assert_grouping_precedes_outcome(
            ("2024-01-01", "2024-06-30"), ("2024-04-01", "2024-12-31")
        )
    message = str(exc.value)
    assert "2024-06-30" in message
    assert "2024-04-01" in message


def test_touching_windows_pass():
    assert_grouping_precedes_outcome(
        ("2023-01-01", "2024-01-01"), ("2024-01-01", "2024-12-31")
    )


def test_partial_overlap_raises():
    with pytest.raises(GroupingLeakageError):
        assert_grouping_precedes_outcome(
            ("2023-01-01", "2024-06-30"), ("2024-01-01", "2024-12-31")
        )


def test_numeric_periods_are_accepted():
    assert_grouping_precedes_outcome((0, 4), (4, 8))
    with pytest.raises(GroupingLeakageError):
        assert_grouping_precedes_outcome((0, 5), (4, 8))


def test_inverted_window_raises():
    with pytest.raises(GroupingLeakageError, match="inverted"):
        assert_grouping_precedes_outcome(
            ("2024-12-31", "2024-01-01"), ("2025-01-01", "2025-12-31")
        )


def test_malformed_period_raises():
    with pytest.raises(GroupingLeakageError, match="start, end"):
        assert_grouping_precedes_outcome(("2024-01-01",), ("2024-02-01", "2024-03-01"))


def test_unreadable_period_raises():
    with pytest.raises(GroupingLeakageError, match="could not be read"):
        assert_grouping_precedes_outcome(("q1", "q2"), ("2024-01-01", "2024-12-31"))
