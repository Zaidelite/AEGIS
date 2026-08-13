"""Collapsible Markdown parliamentary debate transcript component for Streamlit."""

import streamlit as st
from typing import Dict, List, Tuple


def render_collapsible_debate_transcript(
    opening_speeches: Dict[str, str],
    debate_round_1: Dict[str, str],
    debate_round_2: Dict[str, str],
    debate_round_3: Dict[str, str],
    risk_summary: str,
):
    """Render collapsible 'Parliamentary Deliberation Transcript' Streamlit view."""
    with st.expander("View Parliamentary Deliberation & Floor Debate Transcript", expanded=False):
        st.markdown("### Round 1: Member Opening Speeches (Reason, Logic, Facts)")
        for agent_id, speech in opening_speeches.items():
            st.markdown(f"**{agent_id.replace('_', ' ').title()}**:")
            st.info(speech)

        st.markdown("---")
        st.markdown("### Round 2: Fact & Logic Floor Challenges")
        if debate_round_1:
            for pair, challenge in debate_round_1.items():
                st.markdown(f"**Challenge Floor Speech ({pair.replace('_', ' ').title()})**:")
                st.warning(challenge)
        else:
            st.caption("No direct floor challenges recorded.")

        st.markdown("---")
        st.markdown("### Round 3: Rebuttals & Evidence Counter-Proofs")
        if debate_round_2:
            for agent_id, rebuttal in debate_round_2.items():
                st.markdown(f"**Rebuttal ({agent_id.replace('_', ' ').title()})**:")
                st.success(rebuttal)
        else:
            st.caption("No rebuttals recorded.")

        st.markdown("---")
        st.markdown("### Round 4: Closing Floor Arguments")
        if debate_round_3:
            for agent_id, closing in debate_round_3.items():
                st.markdown(f"**Closing Speech ({agent_id.replace('_', ' ').title()})**:")
                st.info(closing)
        else:
            st.caption("No closing speeches recorded.")

        st.markdown("---")
        st.markdown("### Risk Officer Synthesis")
        if risk_summary:
            st.warning(f"**Risk Assessment**:\n\n{risk_summary}")


