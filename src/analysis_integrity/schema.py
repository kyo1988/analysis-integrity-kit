"""FM-05 — configuration schema drift between file and parser."""

from __future__ import annotations

from numbers import Integral
from typing import Any, Collection, Iterable

from .exceptions import SchemaDriftError

__all__ = ["assert_processed_categories"]


def assert_processed_categories(
    processed: int | Collection[Any],
    expected: int | Collection[Any],
    *,
    name: str = "categories",
) -> None:
    """Assert that the categories actually processed match the configuration.

    Failure mode: **FM-05, configuration schema drift.** The nesting of a
    configuration file and the nesting assumed by its parser disagree. The
    parser raises nothing: it reads the outermost level as the category level
    and continues.

    Incident: a configuration nested as language then dimension was read by a
    parser expecting dimension then language. One language code was recorded as
    the sole category, five dimensions were never measured, and a claim about
    bias across 27 languages was built on that output. A single logged line
    reading ``languages_retained: 1`` would have stopped it.

    Count what the parser produced, not what the file contains, and compare it
    against the configured expectation.

    Args:
        processed: Categories the parser actually produced, or their count.
        expected: Categories the configuration declares, or their count.
        name: Label used in the error message, e.g. ``"languages"``.

    Raises:
        SchemaDriftError: If the counts differ, or — when both arguments are
            collections — if the sets differ. Also if either argument is a bare
            string, which would otherwise be read as a set of characters.
    """
    for label, value in (("processed", processed), ("expected", expected)):
        if isinstance(value, (str, bytes)):
            raise SchemaDriftError(
                f"{name}: {label} must be a count or a collection, "
                f"got the single value {value!r}. Wrap it in a list if one "
                f"category is intended"
            )

    if isinstance(processed, Integral) or isinstance(expected, Integral):
        n_processed = _count(processed, name=name, label="processed")
        n_expected = _count(expected, name=name, label="expected")
        if n_processed != n_expected:
            raise SchemaDriftError(
                f"{name}: parser produced a different number of categories than "
                f"configured. Expected {n_expected}, observed {n_processed}"
            )
        return

    got = set(processed)
    want = set(expected)
    if got != want:
        missing = sorted(want - got, key=repr)
        unexpected = sorted(got - want, key=repr)
        raise SchemaDriftError(
            f"{name}: parser produced a different category set than configured. "
            f"Expected {len(want)} ({sorted(want, key=repr)!r}), "
            f"observed {len(got)} ({sorted(got, key=repr)!r}). "
            f"Missing: {missing!r}. Unexpected: {unexpected!r}"
        )


def _count(value: int | Collection[Any], *, name: str, label: str) -> int:
    if isinstance(value, bool):
        raise SchemaDriftError(f"{name}: {label} must be a count or a collection, got a bool")
    if isinstance(value, Integral):
        if value < 0:
            raise SchemaDriftError(f"{name}: {label} count is negative ({value})")
        return int(value)
    if isinstance(value, Iterable):
        return len(set(value))
    raise SchemaDriftError(
        f"{name}: {label} must be a count or a collection, got {type(value).__name__}"
    )
