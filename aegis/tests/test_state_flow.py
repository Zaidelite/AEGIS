"""Unit tests for AEGISState container and parliamentary debate flow state transitions."""

from aegis.workflow.state import AEGISState
from aegis.workflow.flow import AEGISFlow


def test_aegis_state_defaults():
    state = AEGISState(proposal="Test Proposal", category="ai_infra")
    assert state.proposal == "Test Proposal"
    assert state.category == "ai_infra"
    assert state.opening_speeches == {}
    assert state.debate_round_1 == {}
    assert state.debate_round_2 == {}
    assert state.debate_round_3 == {}
    assert state.verdict == ""


def test_aegis_flow_initialization():
    flow = AEGISFlow()
    flow.state.proposal = "Air Cooling vs Liquid Cooling for Data Centers"
    flow.state.category = "ai_infra"
    flow.initialize_session()

    assert "cost" in flow.bench
    assert "risk" in flow.bench
    assert flow.speaker is not None
    assert flow.state.weights["risk"] == 0.30
