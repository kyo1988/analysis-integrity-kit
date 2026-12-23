"""FM-09 — a negative control that cannot tell clean data from corrupted data."""

from __future__ import annotations

from typing import Any, Callable

from .exceptions import ControlIneffectiveError

__all__ = ["assert_control_fails_on_corrupted"]


def assert_control_fails_on_corrupted(
    control_fn: Callable[[Any], Any],
    data: Any,
    corrupt_fn: Callable[[Any], Any],
    *,
    name: str = "negative control",
) -> None:
    """Assert that a negative control passes on clean data and fails on corrupted data.

    Failure mode: **FM-09, a control invalidated upstream.** The control runs,
    passes and is logged as passing, but the structure that would make it
    informative was destroyed earlier in the pipeline, so it cannot fail on any
    input. A control like that is worse than no control, because it certifies
    something it never tested.

    Incident: a weekly shuffle test was applied after the frame had been
    collapsed to one row per user-label pair. With no within-week variation left
    to permute, shuffling changed nothing, and the control was recorded as met
    against its gate on every run.

    A control is admissible only once it has been shown to fail on data that is
    known to be broken and to pass on data that is not. Both halves are checked
    here, because a control that raises on every input also "fails on corrupted
    data" while saying nothing about the corruption.

    ``control_fn`` follows the assertion style used throughout this package: it
    raises when the control does not hold and returns normally when it holds. A
    control written as a predicate should be wrapped so that it raises.

    Args:
        control_fn: The control to audit. Receives a dataset and raises when
            the control does not hold. It is called twice, on ``data`` and then
            on the corrupted version, so it must not modify its input. Fix the
            seed of a control that draws random numbers, so that chance alone
            cannot fail it on clean data.
        data: A clean dataset on which the control is expected to hold.
        corrupt_fn: Function producing a version of ``data`` in which the
            control is known to be violated.
        name: Label used in the error message.

    Raises:
        ControlIneffectiveError: If ``control_fn`` raises on the clean data, if
            ``corrupt_fn`` returns the identical object it was given, or if
            ``control_fn`` passes on the corrupted data.
    """
    # Before corrupt_fn, which might modify the data it is given.
    try:
        control_fn(data)
    except Exception as exc:
        raise ControlIneffectiveError(
            f"{name}: control raised on the clean data it is expected to pass "
            f"({type(exc).__name__}: {exc}). Raising on corrupted data then "
            f"shows nothing about the corruption"
        ) from exc

    corrupted = corrupt_fn(data)

    if corrupted is data:
        raise ControlIneffectiveError(
            f"{name}: corrupt_fn returned the same object it was given, "
            f"so no corruption was applied and the check is vacuous"
        )

    try:
        control_fn(corrupted)
    except Exception:
        return

    raise ControlIneffectiveError(
        f"{name}: control passed on deliberately corrupted data produced by "
        f"{getattr(corrupt_fn, '__name__', repr(corrupt_fn))}. Expected it to "
        f"raise, observed a normal return. A control that cannot fail "
        f"certifies nothing"
    )
