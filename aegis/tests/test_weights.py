"""Unit tests for category weight normalization."""

import pytest
from aegis.voting.weights import (
    CATEGORY_WEIGHTS,
    assert_weights_normalized,
    get_weights_for_category,
)


def test_known_category_weights_sum_to_one():
    """Verify all predefined category weight tables sum to 1.0."""
    for category, weights in CATEGORY_WEIGHTS.items():
        total = sum(weights.values())
        assert abs(total - 1.0) < 1e-6, f"Category '{category}' weights do not sum to 1.0"


def test_get_weights_valid_category():
    weights = get_weights_for_category("mechanical")
    assert "structural" in weights
    assert weights["structural"] == 0.25


def test_get_weights_invalid_category():
    with pytest.raises(ValueError, match="Invalid category"):
        get_weights_for_category("non_existent_category")


def test_assert_weights_normalized_raises():
    invalid_weights = {"cost": 0.5, "risk": 0.2}
    with pytest.raises(ValueError, match="must sum to 1.0"):
        assert_weights_normalized(invalid_weights)
