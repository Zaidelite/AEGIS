"""Per-category role weight table and weight normalization logic."""

from typing import Dict
from aegis.config.categories import validate_category

CATEGORY_WEIGHTS: Dict[str, Dict[str, float]] = {
    "mechanical": {
        "structural": 0.25,
        "risk": 0.20,
        "manufacturing": 0.20,
        "cost": 0.15,
        "maintenance": 0.10,
        "sustainability": 0.10,
    },
    "software": {
        "risk": 0.25,
        "cost": 0.20,
        "maintenance": 0.20,
        "manufacturing": 0.15,  # implementation complexity
        "structural": 0.10,     # architectural robustness
        "sustainability": 0.10,
    },
    "ai_infra": {
        "risk": 0.30,
        "cost": 0.25,
        "maintenance": 0.15,
        "manufacturing": 0.10,
        "structural": 0.10,
        "sustainability": 0.10,
    },
}


def assert_weights_normalized(weights: Dict[str, float]) -> None:
    """Assert that weights sum to 1.0 (within floating point precision)."""
    total = sum(weights.values())
    if not abs(total - 1.0) < 1e-6:
        raise ValueError(f"Category weights must sum to 1.0, got {total:.4f}")


def get_weights_for_category(category: str) -> Dict[str, float]:
    """Retrieve and validate normalized weights for a given proposal category."""
    cat = validate_category(category)
    weights = CATEGORY_WEIGHTS[cat]
    assert_weights_normalized(weights)
    return weights.copy()
