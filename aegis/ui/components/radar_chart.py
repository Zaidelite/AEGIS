"""Streamlit radar chart component."""

import streamlit as st
from typing import Dict
from aegis.output.charts import create_radar_chart


def render_radar_chart_component(speeches: Dict[str, str], weights: Dict[str, float]):
    """Render Plotly radar chart in Streamlit based on parliamentary speech evaluation."""
    fig = create_radar_chart(speeches=speeches, category_weights=weights)
    st.plotly_chart(fig)

