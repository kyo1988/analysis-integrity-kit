import pytest

from analysis_integrity import SchemaDriftError, assert_processed_categories


def test_matching_counts_pass():
    assert_processed_categories(27, 27, name="languages")


def test_matching_sets_pass():
    assert_processed_categories({"a", "b"}, ["b", "a"], name="dimensions")


def test_parser_drift_raises():
    # The recorded FM-05 incident: a mismatched configuration nesting left one
    # language retained where 27 were configured.
    with pytest.raises(SchemaDriftError, match="Expected 27, observed 1"):
        assert_processed_categories(1, 27, name="languages")


def test_missing_dimensions_are_named():
    configured = ["quality", "value", "innovation", "sustainability", "convenience"]
    with pytest.raises(SchemaDriftError) as exc:
        assert_processed_categories(["quality"], configured, name="cep_dimensions")
    message = str(exc.value)
    assert "Missing" in message
    assert "sustainability" in message


def test_unexpected_categories_are_named():
    with pytest.raises(SchemaDriftError) as exc:
        assert_processed_categories(["quality", "surprise"], ["quality"])
    assert "surprise" in str(exc.value)


def test_count_against_collection_compares_counts():
    assert_processed_categories(2, ["a", "b"])
    with pytest.raises(SchemaDriftError):
        assert_processed_categories(3, ["a", "b"])


def test_duplicates_do_not_inflate_the_count():
    assert_processed_categories(["a", "a", "b"], 2)


def test_zero_processed_raises():
    with pytest.raises(SchemaDriftError, match="Expected 5, observed 0"):
        assert_processed_categories([], 5)


def test_negative_count_raises():
    with pytest.raises(SchemaDriftError, match="negative"):
        assert_processed_categories(-1, 5)


def test_bool_is_rejected_as_a_count():
    with pytest.raises(SchemaDriftError, match="bool"):
        assert_processed_categories(True, 1)
