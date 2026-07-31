from datetime import date

import numpy as np
import pytest

from analysis_integrity import TemporalOrderError, assert_temporal_order


def test_predictor_before_target_passes():
    assert_temporal_order(["2024-01-31", "2024-04-30"], ["2024-04-30", "2024-07-31"])


def test_reversed_shift_raises():
    # The recorded FM-03 incident: a variable named for the next period held
    # the previous one, so the regression ran backwards in time.
    predictor = np.array(["2024-04-30", "2024-07-31"], dtype="datetime64[D]")
    target = np.array(["2024-01-31", "2024-04-30"], dtype="datetime64[D]")
    with pytest.raises(TemporalOrderError, match="not observed before"):
        assert_temporal_order(predictor, target, name="freq_t1")


def test_error_message_names_the_first_failing_row():
    with pytest.raises(TemporalOrderError) as exc:
        assert_temporal_order(["2024-04-30"], ["2024-01-31"])
    message = str(exc.value)
    assert "2024-04-30" in message
    assert "2024-01-31" in message


def test_python_date_objects_are_accepted():
    assert_temporal_order([date(2024, 1, 1)], [date(2024, 2, 1)])


def test_numeric_period_indices_are_accepted():
    assert_temporal_order([1, 2, 3], [2, 3, 4])
    with pytest.raises(TemporalOrderError):
        assert_temporal_order([2, 3, 4], [1, 2, 3])


def test_equal_timestamps_fail_under_strict_and_pass_otherwise():
    same = ["2024-01-31", "2024-01-31"]
    with pytest.raises(TemporalOrderError):
        assert_temporal_order(same, same)
    assert_temporal_order(same, same, strict=False)


def test_scalar_inputs_are_accepted():
    assert_temporal_order("2024-01-01", "2024-01-02")


def test_unreadable_input_raises():
    with pytest.raises(TemporalOrderError, match="could not be read"):
        assert_temporal_order(["not-a-date"], ["2024-01-01"])
