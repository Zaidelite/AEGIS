"""Pure function voting engine: weighted tallying, decision variance, confidence scoring, and tie resolution.

No LLM or CrewAI imports permitted in this module.
"""

from typing import Dict, List, Optional
from aegis.voting.schema import Vote

VOTE_VALUES = {"APPROVE": 1.0, "CONDITIONAL": 0.5, "REJECT": 0.0}


def weighted_tally(votes: List[Vote], weights: Dict[str, float]) -> Dict[str, float]:
    """Calculate category-weighted share for APPROVE and REJECT choices.

    CONDITIONAL votes count as 0.5 APPROVE / 0.5 REJECT (ADR-1).
    """
    approve_share = sum(
        weights[v.agent_id]
        * (1.0 if v.decision == "APPROVE" else (0.5 if v.decision == "CONDITIONAL" else 0.0))
        for v in votes
    )
    reject_share = sum(
        weights[v.agent_id]
        * (1.0 if v.decision == "REJECT" else (0.5 if v.decision == "CONDITIONAL" else 0.0))
        for v in votes
    )
    return {"APPROVE": round(approve_share, 4), "REJECT": round(reject_share, 4)}


def decision_disagreement(votes: List[Vote], weights: Dict[str, float]) -> float:
    """Calculate normalized decision variance among voting engineers (ADR-4).

    0.0 = unanimous agreement, 1.0 = 50/50 maximally contested split.
    Formula: 4 * sum(w_i * (x_i - mean_x)^2)
    """
    weighted_mean = sum(weights[v.agent_id] * VOTE_VALUES[v.decision] for v in votes)
    variance = sum(
        weights[v.agent_id] * ((VOTE_VALUES[v.decision] - weighted_mean) ** 2)
        for v in votes
    )
    return round(min(1.0, max(0.0, 4.0 * variance)), 4)


def confidence_score(
    votes: List[Vote], weights: Dict[str, float], evidence_coverage: float
) -> float:
    """Compute reproducible confidence score (0-100%).

    Score = 100 * (0.45 * agreement + 0.25 * avg_self_confidence + 0.20 * evidence_coverage - 0.10 * disagreement_penalty)
    """
    tally = weighted_tally(votes, weights)
    winning_share = max(tally.values())  # 0.0 - 1.0
    avg_self_confidence = sum(weights[v.agent_id] * v.confidence for v in votes)
    disagreement_penalty = decision_disagreement(votes, weights)

    raw_score = 100 * (
        0.45 * winning_share
        + 0.25 * avg_self_confidence
        + 0.20 * evidence_coverage
        - 0.10 * disagreement_penalty
    )
    return round(max(0.0, min(100.0, raw_score)), 2)


def resolve_tie(
    votes: List[Vote],
    weights: Dict[str, float],
    speaker_casting_decision: Optional[str] = None,
) -> str:
    """Resolve final decision incorporating ADR-5 tie-breaking rules.

    If exact 0.50/0.50 split:
      1. If Risk Officer voted REJECT -> CONDITIONAL (conservative safety default)
      2. Otherwise -> Speaker casting vote choice if provided.
    """
    tally = weighted_tally(votes, weights)
    if tally["APPROVE"] == tally["REJECT"]:
        risk_vote = next((v for v in votes if v.agent_id == "risk"), None)
        if risk_vote and risk_vote.decision == "REJECT":
            return "CONDITIONAL"
        if speaker_casting_decision:
            return speaker_casting_decision
        return "CONDITIONAL"

    return "APPROVE" if tally["APPROVE"] > tally["REJECT"] else "REJECT"
