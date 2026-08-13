"""Evidence verification and grounding tools for AEGIS agents."""

import re
from typing import Dict, List
from crewai.tools import tool


@tool("verify_claim_evidence")
def verify_claim_evidence(argument_text: str) -> str:
    """
    Verify if an argument text contains explicit Claim -> Evidence -> Conclusion formatting.
    Returns analysis of evidence presence and grounding quality.
    """
    has_claim = bool(re.search(r"claim\s*:", argument_text, re.IGNORECASE))
    has_evidence = bool(re.search(r"evidence\s*:", argument_text, re.IGNORECASE))
    has_conclusion = bool(re.search(r"conclusion\s*:", argument_text, re.IGNORECASE))

    if has_claim and has_evidence and has_conclusion:
        return "VERIFIED: Argument follows strict Claim -> Evidence -> Conclusion structure."
    elif has_evidence:
        return "PARTIAL: Argument contains evidence statements but lacks structured Claim/Conclusion markers."
    else:
        return "UNVERIFIED: Argument makes assertions without providing supporting evidence statements."


def calculate_transcript_evidence_coverage(debate_transcript: str) -> float:
    """
    Calculate the fraction of arguments in a debate transcript that contain explicit evidence statements.
    Returns a float between 0.0 and 1.0.
    """
    if not debate_transcript.strip():
        return 0.0

    arguments = [arg for arg in debate_transcript.split("\n\n") if arg.strip()]
    if not arguments:
        return 0.0

    grounded_count = sum(
        1 for arg in arguments if re.search(r"evidence\s*:", arg, re.IGNORECASE)
    )
    return round(grounded_count / len(arguments), 4)
