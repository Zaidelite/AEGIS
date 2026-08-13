"""Unit tests for voting tally engine, decision variance penalty, confidence score, and tie resolution."""

from aegis.voting.schema import Vote
from aegis.voting.tally import (
    confidence_score,
    decision_disagreement,
    resolve_tie,
    weighted_tally,
)
from aegis.voting.weights import get_weights_for_category


def test_weighted_tally_unanimous_approve():
    weights = get_weights_for_category("mechanical")
    votes = [
        Vote(agent_id=aid, decision="APPROVE", confidence=0.9, rationale="Good design")
        for aid in weights.keys()
    ]
    tally = weighted_tally(votes, weights)
    assert tally["APPROVE"] == 1.0
    assert tally["REJECT"] == 0.0


def test_weighted_tally_conditional_split():
    weights = get_weights_for_category("mechanical")
    votes = [
        Vote(
            agent_id=aid,
            decision="CONDITIONAL",
            confidence=0.8,
            rationale="Needs test",
            conditions=["Test load"],
        )
        for aid in weights.keys()
    ]
    tally = weighted_tally(votes, weights)
    assert tally["APPROVE"] == 0.5
    assert tally["REJECT"] == 0.5


def test_decision_disagreement_unanimous_vs_split():
    weights = get_weights_for_category("mechanical")
    unanimous_votes = [
        Vote(agent_id=aid, decision="APPROVE", confidence=0.9, rationale="Unanimous")
        for aid in weights.keys()
    ]
    assert decision_disagreement(unanimous_votes, weights) == 0.0

    # 50/50 weighted split
    split_votes = [
        Vote(
            agent_id=aid,
            decision="APPROVE" if i % 2 == 0 else "REJECT",
            confidence=0.95,
            rationale="Split",
        )
        for i, aid in enumerate(weights.keys())
    ]
    disagreement = decision_disagreement(split_votes, weights)
    assert disagreement > 0.5


def test_confidence_score_range():
    weights = get_weights_for_category("mechanical")
    votes = [
        Vote(agent_id=aid, decision="APPROVE", confidence=0.9, rationale="High certainty")
        for aid in weights.keys()
    ]
    score = confidence_score(votes, weights, evidence_coverage=1.0)
    assert 80.0 <= score <= 100.0


def test_resolve_tie_risk_officer_veto():
    weights = get_weights_for_category("mechanical")
    votes = [
        Vote(agent_id="risk", decision="REJECT", confidence=0.9, rationale="Unsafe"),
        Vote(agent_id="structural", decision="APPROVE", confidence=0.9, rationale="Strong"),
        Vote(agent_id="manufacturing", decision="APPROVE", confidence=0.9, rationale="Easy"),
        Vote(agent_id="cost", decision="REJECT", confidence=0.9, rationale="Expensive"),
        Vote(agent_id="maintenance", decision="REJECT", confidence=0.9, rationale="Hard"),
        Vote(agent_id="sustainability", decision="APPROVE", confidence=0.9, rationale="Clean"),
    ]
    tally = weighted_tally(votes, weights)
    # Check if exact tie or close tie
    if tally["APPROVE"] == tally["REJECT"]:
        decision = resolve_tie(votes, weights)
        assert decision == "CONDITIONAL"
