"""Exception types raised by the integrity checks.

Every check in this package fails by raising. No check reports its result
through a return value, because a boolean return can be ignored silently and
the defects this package targets are precisely the ones that do not stop
execution.

``IntegrityError`` derives from ``AssertionError`` so that these checks compose
with test runners and with code that already treats assertion failures as
contract violations.
"""

from __future__ import annotations

__all__ = [
    "IntegrityError",
    "IntervalConsistencyError",
    "DegeneratePredictionError",
    "EvaluationDetachedError",
    "WeightTotalError",
    "TemporalOrderError",
    "GroupingLeakageError",
    "SchemaDriftError",
    "MirrorCopyError",
    "RangeViolationError",
    "ControlIneffectiveError",
]


class IntegrityError(AssertionError):
    """Base class for every integrity violation detected by this package."""


class IntervalConsistencyError(IntegrityError):
    """An interval estimate does not contain its own point estimate (FM-02)."""


class DegeneratePredictionError(IntegrityError):
    """A prediction vector has (near) zero dispersion (FM-06)."""


class EvaluationDetachedError(IntegrityError):
    """An evaluation is insensitive to the fitted parameters it claims to use (FM-06)."""


class WeightTotalError(IntegrityError):
    """A weight vector does not sum to the independently computed population total (FM-08)."""


class TemporalOrderError(IntegrityError):
    """A predictor is observed at or after the target it predicts (FM-03)."""


class GroupingLeakageError(IntegrityError):
    """A group assignment window overlaps the outcome observation window (FM-04)."""


class SchemaDriftError(IntegrityError):
    """The categories actually processed differ from the configured expectation (FM-05)."""


class MirrorCopyError(IntegrityError):
    """A symmetric matrix is a mirror copy rather than two independent measurements (FM-07)."""


class RangeViolationError(IntegrityError):
    """A variable leaves the value range implied by its construct (FM-10)."""


class ControlIneffectiveError(IntegrityError):
    """A negative control does not separate clean data from corrupted data (FM-09)."""
