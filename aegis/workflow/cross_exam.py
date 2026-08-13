"""Dissent-driven pairing algorithm and distance matrix calculation.

Pure functions with no LLM or CrewAI framework dependencies.
"""

import itertools
from typing import Dict, List, Tuple

STANCE_DISTANCE: Dict[Tuple[str, str], float] = {
    ("APPROVE", "REJECT"): 1.0,
    ("REJECT", "APPROVE"): 1.0,
    ("APPROVE", "CONDITIONAL"): 0.5,
    ("CONDITIONAL", "APPROVE"): 0.5,
    ("REJECT", "CONDITIONAL"): 0.5,
    ("CONDITIONAL", "REJECT"): 0.5,
    ("APPROVE", "APPROVE"): 0.0,
    ("REJECT", "REJECT"): 0.0,
    ("CONDITIONAL", "CONDITIONAL"): 0.0,
}


def stance_distance(stance1: str, stance2: str) -> float:
    """Calculate stance opposition distance d(a, b) between 0.0 and 1.0."""
    return STANCE_DISTANCE.get((stance1.upper(), stance2.upper()), 0.0)


def get_all_3_pair_partitions(items: List[str]) -> List[List[Tuple[str, str]]]:
    """Generate all 15 unique 3-pair set partitions for 6 items in O(1)."""
    if len(items) != 6:
        raise ValueError("Partition helper requires exactly 6 items")

    partitions = []
    first = items[0]
    for i in range(1, 6):
        pair1 = (first, items[i])
        rem1 = [x for x in items if x not in pair1]
        second = rem1[0]
        for j in range(1, 4):
            pair2 = (second, rem1[j])
            pair3 = (rem1[1] if j != 1 else rem1[2], rem1[3] if j != 3 else rem1[2])
            rem2 = [x for x in rem1 if x not in pair2]
            pair3 = (rem2[0], rem2[1])
            partitions.append([pair1, pair2, pair3])
    return partitions


def compute_dissent_pairs(
    preliminary_stances: Dict[str, str], weights: Dict[str, float]
) -> List[Tuple[str, str]]:
    """Compute targeted cross-examination pairings.

    1. Evaluates all 15 possible 3-pair partitions for the 6 voting engineers to maximize total distance.
    2. Devil's Advocate is explicitly paired against the leading majority position holder.
    """
    voting_agents = [agent_id for agent_id in weights.keys() if agent_id != "devils_advocate"]

    if len(voting_agents) != 6:
        # Fallback for dynamic benches
        return [(voting_agents[i], voting_agents[(i + 1) % len(voting_agents)]) for i in range(len(voting_agents))]

    partitions = get_all_3_pair_partitions(voting_agents)
    best_partition = partitions[0]
    max_distance = -1.0

    for part in partitions:
        total_dist = sum(
            stance_distance(
                preliminary_stances.get(a, "APPROVE"),
                preliminary_stances.get(b, "APPROVE"),
            )
            for a, b in part
        )
        if total_dist > max_distance:
            max_distance = total_dist
            best_partition = part

    # Check for uniform stance fallback -> round robin
    if max_distance == 0.0:
        pairs = [(voting_agents[i], voting_agents[(i + 1) % 6]) for i in range(6)]
    else:
        # Convert bidirectional pairs to challenger -> target tuples
        pairs = []
        for a, b in best_partition:
            pairs.append((a, b))
            pairs.append((b, a))

    # Devil's Advocate special case: challenge leading majority position holder
    stance_weights: Dict[str, float] = {"APPROVE": 0.0, "REJECT": 0.0, "CONDITIONAL": 0.0}
    for agent_id in voting_agents:
        st = preliminary_stances.get(agent_id, "APPROVE").upper()
        stance_weights[st] += weights.get(agent_id, 0.0)

    leading_stance = max(stance_weights, key=stance_weights.get)
    majority_leader = max(
        voting_agents,
        key=lambda aid: weights.get(aid, 0.0) if preliminary_stances.get(aid, "APPROVE").upper() == leading_stance else -1.0,
    )
    pairs.append(("devils_advocate", majority_leader))

    return pairs
