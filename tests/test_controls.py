import numpy as np
import pytest

from analysis_integrity import (
    ControlIneffectiveError,
    assert_control_fails_on_corrupted,
)


def _clean_frame() -> dict:
    return {"week": [1, 1, 2, 3], "value": [0.4, 0.6, 0.2, 0.9]}


def _collapse_to_one_row_per_pair(frame: dict) -> dict:
    """Drop the within-group variation the control depends on."""
    return {"week": [1], "value": [float(np.mean(frame["value"]))]}


def _assert_weekly_variation(frame: dict) -> None:
    """A control that holds only if week labels still vary within a group."""
    if len(set(frame["week"])) <= 1:
        raise AssertionError("no within-week variation left to permute")


def test_effective_control_passes_the_audit():
    assert_control_fails_on_corrupted(
        _assert_weekly_variation, _clean_frame(), _collapse_to_one_row_per_pair
    )


def test_control_invalidated_upstream_raises():
    # The recorded FM-09 incident: a weekly shuffle test applied after the
    # frame had been collapsed could not fail on any input, and was logged as
    # met on every run.
    def shuffle_control_that_cannot_fail(_frame: dict) -> None:
        return None

    with pytest.raises(ControlIneffectiveError, match="corrupted data"):
        assert_control_fails_on_corrupted(
            shuffle_control_that_cannot_fail,
            _clean_frame(),
            _collapse_to_one_row_per_pair,
            name="weekly_shuffle",
        )


def test_any_raised_exception_type_counts_as_failing():
    def raising_control(frame: dict) -> None:
        if len(set(frame["week"])) <= 1:
            raise ValueError("gate exceeded on corrupted data")

    assert_control_fails_on_corrupted(
        raising_control, _clean_frame(), _collapse_to_one_row_per_pair
    )


def test_a_control_that_raises_on_every_input_raises():
    # It fails on the corrupted data, but it would have failed on anything.
    def control_that_cannot_pass(_frame: dict) -> None:
        raise KeyError("weeks")

    with pytest.raises(ControlIneffectiveError, match="clean data") as exc:
        assert_control_fails_on_corrupted(
            control_that_cannot_pass, _clean_frame(), _collapse_to_one_row_per_pair
        )
    assert "KeyError" in str(exc.value)
    assert isinstance(exc.value.__cause__, KeyError)


def test_the_clean_data_is_judged_before_the_corruption_can_modify_it():
    def corrupt_in_place(frame: dict) -> dict:
        frame["week"] = [1] * len(frame["week"])
        return dict(frame)

    assert_control_fails_on_corrupted(
        _assert_weekly_variation, _clean_frame(), corrupt_in_place
    )


def test_a_control_that_only_inspects_untouched_columns_raises():
    # A control reading a column the corruption never reaches cannot notice it.
    def control_on_untouched_column(frame: dict) -> None:
        if not frame["value"]:
            raise AssertionError("no values")

    with pytest.raises(ControlIneffectiveError):
        assert_control_fails_on_corrupted(
            control_on_untouched_column, _clean_frame(), _collapse_to_one_row_per_pair
        )


def test_identity_corruption_is_rejected_as_vacuous():
    with pytest.raises(ControlIneffectiveError, match="same object"):
        assert_control_fails_on_corrupted(
            _assert_weekly_variation, _clean_frame(), lambda frame: frame
        )


def test_error_message_names_the_corruption():
    with pytest.raises(ControlIneffectiveError) as exc:
        assert_control_fails_on_corrupted(
            lambda frame: None, _clean_frame(), _collapse_to_one_row_per_pair
        )
    assert "_collapse_to_one_row_per_pair" in str(exc.value)
