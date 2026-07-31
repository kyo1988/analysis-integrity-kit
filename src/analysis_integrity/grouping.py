"""FM-04 — group assignment derived from the outcome window."""

from __future__ import annotations

from typing import Any, Sequence

from .exceptions import GroupingLeakageError
from .temporal import _as_ordered

__all__ = ["assert_grouping_precedes_outcome"]


def assert_grouping_precedes_outcome(
    group_period: Sequence[Any],
    outcome_period: Sequence[Any],
    *,
    name: str = "grouping",
) -> None:
    """Assert that the group-assignment window ends before the outcome window.

    Failure mode: **FM-04, outcome-derived grouping.** Strata, quantiles or
    cohorts are computed from information observed in the same window as the
    outcome, so part of the between-group difference arises mechanically.

    Incident: purchase-volume quartiles were recomputed within each quarter
    rather than from a fixed prior window, so a monotone pattern across
    quartiles (R-squared rising to 0.472 in the top group) could be produced by
    the construction alone. Such patterns look like findings, which is exactly
    why they attract little scrutiny.

    Windows are treated as half-open, so a group window ending at the instant
    the outcome window opens is accepted.

    Args:
        group_period: ``(start, end)`` of the window used to assign groups.
        outcome_period: ``(start, end)`` of the outcome observation window.
        name: Label used in the error message.

    Raises:
        GroupingLeakageError: If either period is malformed or inverted, or if
            the group window extends into the outcome window.
    """
    g_start, g_end = _as_period(group_period, name=name, label="group_period")
    o_start, o_end = _as_period(outcome_period, name=name, label="outcome_period")

    if g_end > o_start:
        raise GroupingLeakageError(
            f"{name}: group-assignment window overlaps the outcome window. "
            f"Expected group end <= outcome start, observed group end={g_end} "
            f"> outcome start={o_start} "
            f"(group=[{g_start}, {g_end}], outcome=[{o_start}, {o_end}])"
        )


def _as_period(period: Sequence[Any], *, name: str, label: str) -> tuple[Any, Any]:
    values = list(period)
    if len(values) != 2:
        raise GroupingLeakageError(
            f"{name}: {label} must be a (start, end) pair, got {len(values)} element(s)"
        )
    try:
        arr = _as_ordered(values, name=name, label=label)
    except Exception as exc:
        raise GroupingLeakageError(
            f"{name}: {label} could not be read as dates or numbers ({exc})"
        ) from exc
    start, end = arr[0], arr[1]
    if start > end:
        raise GroupingLeakageError(
            f"{name}: {label} is inverted, start={start} > end={end}"
        )
    return start, end
