"""Risk register extraction and JSON serialization for AEGIS."""

import json
from typing import Dict, Any, List


def extract_risk_register(
    proposal: str, category: str, risk_summary: str
) -> Dict[str, Any]:
    """Structure risk summary into a standardized risk register dictionary."""
    return {
        "proposal": proposal,
        "category": category,
        "risk_summary": risk_summary,
        "status": "REVIEWED",
    }


def save_risk_register_json(
    risk_data: Dict[str, Any], filepath: str = "risk_register.json"
) -> None:
    """Save risk register dictionary to JSON file."""
    with open(filepath, "w") as f:
        json.dump(risk_data, f, indent=2)
