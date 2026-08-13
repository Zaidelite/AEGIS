"""Streamlit parliamentary speech cards component."""

import streamlit as st
from typing import Dict


def render_speech_cards(speeches: Dict[str, str]):
    """Render individual parliamentary member speech cards in Streamlit."""
    st.markdown("### Parliamentary Member Speech Cards")
    if not speeches:

        st.info("No speeches available.")
        return

    items = [(k, v) for k, v in speeches.items() if k != "speaker_framing"]
    cols = st.columns(min(len(items), 3))
    for i, (agent_id, speech) in enumerate(items):
        with cols[i % len(cols)]:
            st.subheader(agent_id.replace("_", " ").title())
            st.info(speech[:300] + ("..." if len(speech) > 300 else ""))

