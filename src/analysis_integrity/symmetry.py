"""FM-07 — an asymmetric quantity forced into a symmetric container."""

from __future__ import annotations

from typing import Any

import numpy as np

from ._args import require_tolerance
from .exceptions import MirrorCopyError

__all__ = ["assert_not_mirror_copy"]


def assert_not_mirror_copy(
    matrix: Any,
    *,
    tol: float = 0.0,
    name: str = "matrix",
) -> None:
    """Assert that a square matrix is not a mirror copy of one triangle.

    Failure mode: **FM-07, forced symmetrisation.** A directional quantity is
    stored in a symmetric container by copying one triangle into the other.
    Half the cells are then duplicates rather than measurements, and any summary
    computed over the matrix double-counts them.

    Incident: conditional duplication rates, which are asymmetric by
    construction, were stored by copying the upper triangle into the lower one.
    The weighted mean absolute deviation computed from that matrix
    (0.015863) was therefore not a summary of independent observations. The
    heatmap looked entirely normal.

    A genuinely symmetric quantity will trip this check. That is intended: it
    forces the symmetry to be justified rather than assumed.

    A pair that is missing on both sides is itself mirrored, so it counts as
    matching and cannot hide a copied triangle. A pair missing on one side only
    is a real difference between the triangles.

    Args:
        matrix: Square 2-D array.
        tol: Absolute tolerance below which two mirrored cells count as equal.
        name: Label used in the error message.

    Raises:
        MirrorCopyError: If the input is not a square 2-D array, if it is
            smaller than 2x2, or if every off-diagonal pair matches its mirror.
    """
    tol = require_tolerance(tol, name=name, label="tol", error=MirrorCopyError)
    arr = np.asarray(matrix, dtype=float)

    if arr.ndim != 2 or arr.shape[0] != arr.shape[1]:
        raise MirrorCopyError(
            f"{name}: expected a square 2-D matrix, observed shape {arr.shape}"
        )
    n = arr.shape[0]
    if n < 2:
        raise MirrorCopyError(
            f"{name}: matrix is {n}x{n} and has no off-diagonal pairs to compare"
        )

    rows, cols = np.triu_indices(n, k=1)
    upper = arr[rows, cols]
    lower = arr[cols, rows]

    finite = np.isfinite(upper) & np.isfinite(lower)
    diff = np.zeros(upper.shape)
    diff[finite] = np.abs(upper[finite] - lower[finite])
    same_non_finite = (np.isnan(upper) & np.isnan(lower)) | (
        np.isinf(upper) & (upper == lower)
    )
    matched = (finite & (diff <= tol)) | same_non_finite
    n_pairs = int(matched.size)
    n_matched = int(np.count_nonzero(matched))

    if n_matched == n_pairs:
        raise MirrorCopyError(
            f"{name}: every off-diagonal pair equals its mirror "
            f"({n_matched} of {n_pairs} pairs, max |M[i,j] - M[j,i]| = "
            f"{float(diff.max()):.6g}, tol={tol:.3g}). "
            f"The lower triangle carries no independent information"
        )
