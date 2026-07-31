import numpy as np
import pytest

from analysis_integrity import MirrorCopyError, assert_not_mirror_copy


def test_independently_computed_asymmetric_matrix_passes():
    matrix = np.array(
        [
            [1.00, 0.31, 0.12],
            [0.44, 1.00, 0.27],
            [0.19, 0.35, 1.00],
        ]
    )
    assert_not_mirror_copy(matrix, name="duplication_of_purchase")


def test_mirrored_triangle_raises():
    # The recorded FM-07 incident: conditional duplication rates stored by
    # copying the upper triangle into the lower one.
    upper = np.array(
        [
            [1.00, 0.31, 0.12],
            [0.00, 1.00, 0.27],
            [0.00, 0.00, 1.00],
        ]
    )
    mirrored = np.triu(upper, 1) + np.triu(upper, 1).T + np.diag(np.diag(upper))
    with pytest.raises(MirrorCopyError, match="every off-diagonal pair"):
        assert_not_mirror_copy(mirrored, name="duplication_of_purchase")


def test_error_message_reports_pair_counts():
    mirrored = np.array([[1.0, 0.5], [0.5, 1.0]])
    with pytest.raises(MirrorCopyError) as exc:
        assert_not_mirror_copy(mirrored)
    assert "1 of 1 pairs" in str(exc.value)


def test_a_single_asymmetric_pair_is_enough_to_pass():
    matrix = np.array(
        [
            [1.0, 0.5, 0.5],
            [0.5, 1.0, 0.5],
            [0.5, 0.4, 1.0],
        ]
    )
    assert_not_mirror_copy(matrix)


def test_diagonal_is_ignored():
    matrix = np.array([[7.0, 0.1], [0.2, 7.0]])
    assert_not_mirror_copy(matrix)


def test_tolerance_can_treat_near_equality_as_a_copy():
    matrix = np.array([[1.0, 0.5], [0.5 + 1e-12, 1.0]])
    assert_not_mirror_copy(matrix, tol=0.0)
    with pytest.raises(MirrorCopyError):
        assert_not_mirror_copy(matrix, tol=1e-9)


def test_non_square_input_raises():
    with pytest.raises(MirrorCopyError, match="square"):
        assert_not_mirror_copy(np.zeros((2, 3)))


def test_one_by_one_matrix_raises():
    with pytest.raises(MirrorCopyError, match="no off-diagonal pairs"):
        assert_not_mirror_copy([[1.0]])
