"""Unit tests for dissent-driven stance distance metrics and pairing algorithm."""

from aegis.voting.weights import get_weights_for_category
from aegis.workflow.cross_exam import (
    compute_dissent_pairs,
    get_all_3_pair_partitions,
    stance_distance,
)


def test_stance_distance_matrix():
    assert stance_distance("APPROVE", "REJECT") == 1.0
    assert stance_distance("REJECT", "APPROVE") == 1.0
    assert stance_distance("APPROVE", "CONDITIONAL") == 0.5
    assert stance_distance("APPROVE", "APPROVE") == 0.0
    assert stance_distance("REJECT", "REJECT") == 0.0


def test_get_all_3_pair_partitions_count():
    agents = ["structural", "risk", "manufacturing", "cost", "maintenance", "sustainability"]
    partitions = get_all_3_pair_partitions(agents)
    assert len(partitions) == 15


def test_compute_dissent_pairs_opposing_stances():
    weights = get_weights_for_category("mechanical")
    stances = {
        "structural": "APPROVE",
        "risk": "REJECT",
        "manufacturing": "APPROVE",
        "cost": "REJECT",
        "maintenance": "APPROVE",
        "sustainability": "REJECT",
    }
    pairs = compute_dissent_pairs(stances, weights)
    # Check Devil's Advocate pairing is included
    da_pair = [p for p in pairs if p[0] == "devils_advocate"]
    assert len(da_pair) == 1
    # Structural is highest weighted APPROVE (0.25 vs 0.20)
    assert da_pair[0][1] == "structural"


def test_compute_dissent_pairs_uniform_fallback():
    weights = get_weights_for_category("mechanical")
    stances = {aid: "APPROVE" for aid in weights.keys()}
    pairs = compute_dissent_pairs(stances, weights)
    assert len(pairs) == 7  # 6 round robin + 1 DA pair
