"""Executable checks for implementation defects that do not stop execution.

Each check corresponds to a failure mode documented in ``docs/failure-modes.md``
and to a defect that survived undetected in the author's own published
analysis. Every check raises on failure; none reports through a return value.
"""

from __future__ import annotations

from .controls import assert_control_fails_on_corrupted
from .exceptions import (
    ControlIneffectiveError,
    DegeneratePredictionError,
    EvaluationDetachedError,
    GroupingLeakageError,
    IntegrityError,
    IntervalConsistencyError,
    MirrorCopyError,
    RangeViolationError,
    SchemaDriftError,
    TemporalOrderError,
    WeightTotalError,
)
from .grouping import assert_grouping_precedes_outcome
from .intervals import assert_interval_contains_point
from .predictions import assert_evaluation_uses_fit, assert_predictions_vary
from .ranges import assert_in_range
from .schema import assert_processed_categories
from .symmetry import assert_not_mirror_copy
from .temporal import assert_temporal_order
from .weights import assert_weight_total

__version__ = "0.1.0"

__all__ = [
    "__version__",
    # checks
    "assert_control_fails_on_corrupted",
    "assert_evaluation_uses_fit",
    "assert_grouping_precedes_outcome",
    "assert_in_range",
    "assert_interval_contains_point",
    "assert_not_mirror_copy",
    "assert_predictions_vary",
    "assert_processed_categories",
    "assert_temporal_order",
    "assert_weight_total",
    # exceptions
    "IntegrityError",
    "ControlIneffectiveError",
    "DegeneratePredictionError",
    "EvaluationDetachedError",
    "GroupingLeakageError",
    "IntervalConsistencyError",
    "MirrorCopyError",
    "RangeViolationError",
    "SchemaDriftError",
    "TemporalOrderError",
    "WeightTotalError",
]
