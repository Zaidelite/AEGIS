"""Category definitions and validation logic for AEGIS proposals."""

from typing import Set

VALID_CATEGORIES: Set[str] = {"mechanical", "software", "ai_infra"}


def is_valid_category(category: str) -> bool:
    """Check if the provided category string is valid."""
    return category.lower() in VALID_CATEGORIES


def validate_category(category: str) -> str:
    """
    Validate and normalize proposal category.
    Raises ValueError if category is unknown.
    """
    cat_clean = category.lower().strip()
    if cat_clean not in VALID_CATEGORIES:
        raise ValueError(
            f"Invalid category '{category}'. Allowed categories: {sorted(list(VALID_CATEGORIES))}"
        )
    return cat_clean
